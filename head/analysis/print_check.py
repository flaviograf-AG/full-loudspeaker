# Forked from printed-transmission-line-speaker/analysis/print_check.py @ 7afe734 (MIT); parts and print positions of the
# closed head (plan Task 10), the head's overhangs sorted into three bins. Head revision 2026-12-22, Task 7: the parts come from
# the report, the tail's overhangs are sorted the same way, the seam test piece joins, the seam's two overhangs are named and the
# ribs are measured slice by slice.
"""print_check.py - how the parts of closed_head.blend print: bed fit, footing, and what overhangs.

Run headless, from the project folder (reads the .blend, writes closed_head_print_check.json, changes nothing else):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b closed_head.blend --python analysis/print_check.py

The parts are the ones the build reports (closed_head_report.json: its parts and its test pieces, and the guard's plugs and
magnet test piece), each looked at in its print position (PRINT_UP, the way export_stl.py turns it): the head nose up (-Y up)
with the ribs' snap-off support inside it, as its print file holds them (CH_HeadPrint, 2026-12-23)
on its seam face (Y 110), the tail tip up (+Y up) on its spigot's front end (Y 82), the ring round the driver on its back, the
drilling guide upside down (-Z up), the test pieces as the head prints. A part the report names and PRINT_UP does not stops the
check. The 30-degree overhangs (flatter than 30 degrees from level) that need supports are also split (design 2026-12-22,
printing: supports only under the tail's seam ring; the head's front contact face, which printed on supports, went with the flower:
on the Q head only the wool holder's snap-off support remains, spec check 4):
  head:  inside_bubble_over_45_cm2  face centre in the bubble's air, steeper than 45 degrees (must be none: no supports inside)
         other_overhang_cm2         everything else
  tail:  seam_ring_overhang_cm2     the seam face, round the spigot (|y - Y_SEAM| < 1.2, facing -Y): printed on outside supports
         inside_over_45_cm2         face centre in the tail's air, steeper than 45 degrees (must be none)
         other_overhang_cm2         everything else
Named, so the owner knows where to look (Task 3 review, P-T3-3): the O-ring groove's rear ledge on the tail (flat, facing the
tail's bed), each seam countersink's front crescent on the head, and both again on the seam test piece; and the tail's 2 mm lip in
front of the groove. The ribs' rear edges stand on the snap-off support (owner 2026-12-23): their faces are summed apart
(on_support), and each rib is cut every 0.1 mm up from the bed: the support's foot, the band where only its tabs cross, and where
the rib runs whole onto the ring.
The protector's magnets are printed into the head (Q head, plan Task 5): the print pauses where their pockets are done, the magnets
drop in, and the pockets' roofs bridge over them (20.5 mm). On the head and the magnet test piece the roofs are summed apart
(magnet_roofs), and the block pause gives the layer (layer_y, and its height above the bed), each roof's span and other_starts: every
other face that faces the bed (flatter than 45 degrees from level) within PAUSE_BAND of that layer, where the pause would spoil it
(plan review focus 4). Each part's widest other bridge is named too (bridge_max_mm, at the 45-degree threshold).
The head's gel pads (Q head, plan Task 6) sit in 1 mm pockets in lands 1 mm proud of the floor; the pockets' front walls and the
lands' rear walls face the bed. They are summed apart (pad_walls; ruling R27), found on the pads' outlines as the build reports
them, and given per pad (pad_walls_by_pad) and in all (pad_walls_cm2), at the 30-degree threshold, so that other_overhang_cm2
still shows any new face.

Prior art checked: the overhang test is the one slicers and Blender's 3D-Print Toolbox use (a face whose normal
points down within a threshold angle of straight down). Thresholds: 30 degrees from level, the default of
OrcaSlicer, which Anycubic Slicer Next is built on, and 45 degrees, the usual design rule. Bed: OrcaSlicer's
published profile "Anycubic Kobra 3 Max 0.4 nozzle" (printable 426 x 420 with X 0-3 and 423-426 excluded, height
501). A slicer's own preview stays the final word; this script exists because no slicer could be run here. The rib
slices are a plane-triangle cut in numpy, as a slicer's first step does (the 3D-Print Toolbox has no free-standing-height check).

What it reports per part
  fit          footprint and height against the bed, with the spare room; bed_model_y (or _z): the model coordinate on the bed
  footing      area on the bed, where the centre of gravity stands relative to it
  pause        (head, magnet test piece) the pause's layer, the roofs over the magnets and what else starts there
  overhangs    area per threshold, split three ways:
                 from the bed  - nothing of the part (or the print film) underneath: a slicer set to
                                 'supports on build plate only' supports these
                 over the part - something of the part underneath: left alone by that setting
                 bridges       - faces with a wall on both sides no more than BRIDGE_MAX apart: print without supports
                 on_support    - (head) the ribs' rear edges, on the snap-off support's tabs and bridged between them
                 magnet_roofs  - (head, magnet test piece) the magnets' pockets' roofs, bridged over them after the pause
                 pad_walls     - (head) the gel pads' pocket and land walls, 1 mm steps that print without supports
  support      volume of the columns from the bed to those overhangs (what supports would fill, before density)
"""
import bpy, bmesh, os, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import layout                     # noqa: E402  (FLOOR_IN_Z, Z4, Y_SEAM)
import bubble                     # noqa: E402  (the tail's inside behind its bore: bubble.inner_r, as the build's tail_inner_r)
REP = json.load(open(os.path.join(HERE, 'closed_head_report.json')))
IN_YR = np.array(REP['bubble']['inner_yr'])          # the bubble's inner outline (y, r), from the build
SPIGOT = REP['tail']['spigot']                       # the tail's spigot as measured by the build (r_in, r_out, y0, y1)
SEAM = REP['seam']
# the head's print file is the head joined to the ribs' snap-off support (2026-12-23): what prints, so what is looked at here
PRINT_SOURCE = {'CH_Head': REP['rib_support']['print_object']['name']}
REAR_Y = REP['cage_ribs']['rear_y']   # the ribs' rear edges, on the support's tabs
RIB_HALF_T = 1.5                      # half the ribs' thickness (RIB_T 3.0 in the build)
POCKETS = REP['magnets']['pockets']   # the head magnets' printed-in pockets, as built (plan Task 5)
ROOF_PARTS = ('head', 'magnet_test')  # the parts that hold them: the head, and the test piece cut from it in place
PAUSE_BAND = layout.PAUSE_BAND        # mm either side of the pause's layer where nothing else may start facing the bed (0.5; the
                                      # pads' layout keeps their walls out of it too, layout.pad_problems)
PAD_LP = REP['pads'][0]['land_plane']   # the pads' land face (plan Task 6); their walls rise 1 mm from it, to the floor or the pocket's
PAD_WALL_H = max(layout.LAND_PROUD, layout.PAD_POCKET)   # bottom
PAD_RIMS = []                         # per pad as built (the report's place and turn): its pocket's and its land's outline as segments
for _p in REP['pads']:
    _pad = layout.Pad(_p['name'], _p['kind'], _p['x'], _p['y'], _p['angle_deg'])
    for _grow in (layout.PAD_CLEAR, layout.PAD_CLEAR + layout.LAND_MARGIN):
        _xy = layout.pad_outline(_pad, _grow)
        PAD_RIMS.append((_p['name'], _xy, np.roll(_xy, -1, axis=0) - _xy, _xy.min(axis=0) - 0.1, _xy.max(axis=0) + 0.1))


def on_roof(c, n):
    """which magnet pocket's roof a face facing the bed lies on (its index in POCKETS), or None: a face square to Y facing +Y (into
    the pocket) at the roof's Y, its centre within the pocket's disc"""
    if n.y <= 0.99:
        return None
    for k, p in enumerate(POCKETS):
        if abs(c.y - p['roof_y']) < 0.02 and math.hypot(c.x - p['centre_xz'][0], c.z - p['centre_xz'][1]) < REP['magnets']['pocket_mm'][0] / 2 + 0.05:
            return k
    return None


def on_pad_wall(c, n):
    """which pad's wall a face facing the bed lies on (its name), or None: a face square to Z, its centre in the 1 mm band above the
    land face and within 0.02 mm of the pad's pocket outline or land outline in plan"""
    if abs(n.z) > 0.01 or not PAD_LP - 0.01 < c.z < PAD_LP + PAD_WALL_H + 0.01:
        return None
    q = np.array((c.x, c.y))
    for name, a, e, lo, hi in PAD_RIMS:
        if (q < lo).any() or (q > hi).any():
            continue
        t = np.clip(((q - a) * e).sum(axis=1) / (e * e).sum(axis=1), 0.0, 1.0)
        if np.hypot(*(a + t[:, None] * e - q).T).min() < 0.02:
            return name
    return None


def on_rib_rear_edge(c, n):
    """a face facing the bed on a rib's rear edge: at Y REAR_Y, within a rib's thickness of its plane and within its rear edge's
    radii (review 2026-12-23, M1: a face at that Y anywhere else is looked at like any other)"""
    if abs(c.y - REAR_Y) >= 0.05 or n.y <= 0.99:
        return False
    x, z = c.x, c.z - layout.Z4
    for rb in REP['cage_ribs']['ribs']:
        th = math.radians(rb['azimuth_deg'])
        v, w = x * math.sin(th) - z * math.cos(th), x * math.cos(th) + z * math.sin(th)
        if abs(w) <= RIB_HALF_T + 0.05 and rb['rear_edge_r'][0] - 0.05 <= v <= rb['rear_edge_r'][1] + 0.05:
            return True
    return False
BED = (420.0, 420.0, 500.0)
BRIDGE_MAX = 35.0                 # mm; PETG bridges this far with little sag (the rear bend's ribs are 32.5 apart)
BRIDGE_MAX_INSIDE = 40.0          # mm, inside the head's bubble: the wool holder's hoops run straight from strut to strut, and
                                  # TL v2's slicer check (2026-12-10, build_tl_v2.py) printed them as plain 16 to 40 mm strings;
                                  # hidden in the bubble, a little sag costs nothing, and supports there could not come out
UP_Y, DOWN_Y, DOWN_Z, UP_Z = Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, -1)), Vector((0, 0, 1))
PRINT_UP = {'CH_Head': ('head', DOWN_Y),               # nose up, on its seam face
            'CH_Tail': ('tail', UP_Y),                 # tip up, on its spigot's front end
            'CH_Ring': ('ring', DOWN_Y),               # ring round the driver: back on the bed, ES curve up
            'CH_Guard': ('guard', UP_Y),               # driver protector: front face on the bed
            'CH_GuardPlugs': ('guard_plugs', UP_Y),    # its four plugs, on their flat ends
            'CH_MagnetTest': ('magnet_test', DOWN_Y),  # piece of the head round one magnet pocket, as the head prints
            'CH_DrillGuide': ('drill_guide', DOWN_Z),  # upside down: the frame's top on the bed
            'CH_CableGuide': ('cable_guide', UP_Z),    # on its lip, as it lies on the box top (2026-12-23)
            'CH_FootTest': ('foot_test', DOWN_Y),      # a piece of the head (a front foot and its scoop), as it prints
            'CH_PadTest': ('pad_test', DOWN_Y),        # the floor round the bean's pocket and a corner oval's, as the head prints
            'CH_SeamTest': ('seam_test', DOWN_Y)}      # the seam's two rings: the head's ring on its seam face, the tail's (turned
                                                       # over) on its spigot's end
NAMES = list(REP['parts']) + ['CH_GuardPlugs', 'CH_MagnetTest'] + list(REP['test_pieces'])
if [n for n in NAMES if n not in PRINT_UP]:
    raise RuntimeError('print_check: no print direction for %s' % [n for n in NAMES if n not in PRINT_UP])
PARTS = [(PRINT_UP[n][0], n, PRINT_UP[n][1]) for n in NAMES]


def level_axes(up):
    """the two model axes that lie flat on the bed for this print direction"""
    return (0, 2) if abs(up.y) > 0.5 else (0, 1)


def cells(faces):
    """overhangs summed in 10 mm cells, largest first: where to look"""
    acc = {}
    for a, (x, y, z) in faces:
        k = (10 * round(x / 10), 10 * round(y / 10), 10 * round(z / 10))
        acc[k] = acc.get(k, 0.0) + a
    return [[list(k), round(v / 100, 2)] for k, v in sorted(acc.items(), key=lambda kv: -kv[1])[:15]]


def in_scoop(p):
    """in a front foot's scoop (head revision, Task 4): the scoop dents the bubble's flank inside its outline, but its air is
    the outside's. Beyond halfway between its face and its inner wall (layout.scoop_x, off half the report's wall_mm)"""
    s = REP['scoops']
    for xs, ys in s['feet']:                                     # each front foot's stud (not xf: the scoop's face, Task 4 review, M7)
        if p.x * xs > 0 and abs(p.x) > layout.scoop_x(s['face_x'], ys, p.y, p.z, s['wall_mm'] / 2):
            return True
    return False


def in_bubble(c, n):
    """the air side of a face (head only) is the bubble's air: inside its inner outline, above the inner floor, and not
    in a front foot's scoop"""
    p = c + n * 0.3
    if not IN_YR[0, 0] <= p.y <= IN_YR[-1, 0]:
        return False
    return (math.hypot(p.x, p.z - layout.Z4) < float(np.interp(p.y, IN_YR[:, 0], IN_YR[:, 1])) + 0.5
            and p.z > layout.FLOOR_IN_Z - 0.5 and not in_scoop(p))


def in_tail(c, n):
    """the air side of a face (tail only) is the tail's air: inside the spigot's bore, then the bubble's inside, to its point"""
    p = c + n * 0.3
    if not SPIGOT['y0'] <= p.y <= REP['bubble_shape']['inner_end_y']:
        return False
    return math.hypot(p.x, p.z - layout.Z4) < min(SPIGOT['r_in'], bubble.inner_r(p.y)) + 0.5


def load(names):
    bm = bmesh.new()
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is not None:
            bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.faces.ensure_lookup_table(); bm.normal_update()
    return bm


def mass_props(bm):
    vt = 0.0; c = Vector((0, 0, 0))
    for f in bm.faces:
        a, b, d = (v.co for v in f.verts)
        v = a.dot(b.cross(d)) / 6.0
        vt += v; c += v * (a + b + d) / 4.0
    return abs(vt), c / vt


def span(tree, p, up, along=None):
    """shortest way across an overhanging face: the smallest wall-to-wall distance along level lines through p, in
    8 directions (TL v2 looked along the two level axes only; a ring's chord between two struts, as the wool holder's
    hoops have, runs at any angle). Looked for 0.3, 2 and 6 mm below the face, because a ceiling that slopes a few
    degrees sideways is hit by a level ray just under it; only hits on walls count, and only from a point in the air: a point
    that lies in the plastic below a short ledge (the O-ring groove's, 5.4 mm tall) sees the ledge's own walls from behind and
    is no bridge (Task 7). None if a side is open."""
    i1, i2 = level_axes(up)
    e1, e2 = Vector([1.0 if i == i1 else 0.0 for i in range(3)]), Vector([1.0 if i == i2 else 0.0 for i in range(3)])
    dirs = [e1 * math.cos(math.pi * k / 8) + e2 * math.sin(math.pi * k / 8) for k in range(8)]
    if along is not None:                          # and along the face's own long side: a bridge runs that way
        a_ = along - up * along.dot(up)
        if a_.length > 1e-6:
            dirs.append(a_.normalized())
    best = None
    for below in (0.3, 2.0, 6.0):
        q = p - up * below
        for a in dirs:
            h1, h2 = tree.ray_cast(q, a, 400.0), tree.ray_cast(q, -a, 400.0)
            if h1[0] is None or h2[0] is None or h1[1].dot(a) > 0.0 or h2[1].dot(a) < 0.0:
                continue                           # a side open, or q in the plastic (a wall met from behind)
            if abs(h1[1].dot(up)) < 0.5 and abs(h2[1].dot(up)) < 0.5:
                d = h1[3] + h2[3]
                best = d if best is None else min(best, d)
    return best


# ---- the seam's named spots (P-T3-3) and the tail's lip, measured on the faces
def face_arrays(bm):
    """centres, normals, areas and corners of a triangulated bmesh, as numpy arrays"""
    C = np.array([tuple(f.calc_center_median()) for f in bm.faces])
    N = np.array([tuple(f.normal) for f in bm.faces])
    A = np.array([f.calc_area() for f in bm.faces])
    V = np.array([[tuple(v.co) for v in f.verts] for f in bm.faces])
    return C, N, A, V


def overhang_deg(N, up):
    """how far each face leans past vertical, facing the bed (0 a wall, 90 a flat ceiling; negative: it faces up)"""
    return np.degrees(np.arcsin(np.clip(-(N @ np.array(tuple(up))), -1.0, 1.0)))


def spot(sel, F, up, dist):
    """a named spot: its faces that overhang more than 45 degrees, their area, the steepest, how tall the band is along the
    print axis and how wide it is across its own axis (dist: each corner's distance from that axis)"""
    C, N, A, V = F
    od = overhang_deg(N, up)
    m = sel & (od > 45.0)
    if not m.any():
        return dict(cm2=0.0, faces=0)
    corners = V[m].reshape(-1, 3)
    h = corners @ np.array(tuple(up)); w = dist(corners)
    return dict(cm2=round(float(A[m].sum()) / 100, 3), faces=int(m.sum()), steepest_deg=round(float(od[m].max()), 1),
                height_mm=round(float(h.max() - h.min()), 2), width_mm=round(float(w.max() - w.min()), 2),
                model_y=round(float(np.average(C[m][:, 1], weights=A[m])), 2))


def crescents(F, up, to_head=lambda p: p, n_to_head=lambda n: n):
    """each seam countersink (ISO 10642, 90 degrees) on the head: the faces round the screw's axis, from its head's top to the
    clearance hole, that lie on the 90-degree cone (their normal 45 degrees off the axis, not the hole's wall); of them the ones
    that overhang more than 45 degrees in this print, the front crescent. to_head: from the part's coordinates to the head's"""
    C, N, A, V = F
    Ch, Nh = to_head(C), n_to_head(N)
    R = SEAM['csk']['head_d_mm'] / 2
    each = []
    for s in SEAM['built']['screws']:
        p, ax = np.array(s['p_xyz']), np.array(s['axis']) / np.linalg.norm(s['axis'])
        t = (Ch - p) @ ax
        rr = np.linalg.norm(Ch - p - np.outer(t, ax), axis=1)
        sel = (t > s['csk_top_mm'] - 0.5) & (t < s['csk_top_mm'] + R + 0.5) & (rr < R + 0.3) & (np.abs(np.abs(Nh @ ax) - math.sqrt(0.5)) < 0.2)

        def dist(P, p=p, ax=ax):
            P = to_head(P)
            return np.linalg.norm(P - p - np.outer((P - p) @ ax, ax), axis=1)
        lean = np.degrees(np.arcsin(np.clip(-(N[sel] @ np.array(tuple(up))), -1, 1))) if sel.any() else [0.0]
        each.append(dict(az_deg=s['az_deg'], seat_faces=int(sel.sum()), seat_lean_deg=round(float(max(lean)), 1), **spot(sel, F, up, dist)))
    return dict(cm2=round(sum(e['cm2'] for e in each), 3), steepest_deg=max(e.get('steepest_deg', 0.0) for e in each), each=each,
                where='on the head\'s outside at Y %.0f, the side of each countersink, at its pocket\'s bottom, that faces the bed' % SEAM['built']['screws'][0]['p_xyz'][1],
                note='if one prints rough, finish it with a 90-degree countersink bit (README)')


def groove_spots(F, up, to_tail=lambda p: p, n_to_tail=lambda n: n):
    """the O-ring groove on the tail's spigot: its rear ledge (the wall toward the seam, facing the spigot's front end) and its front
    wall, whose distance from the spigot's front end is the lip. to_tail: from the part's coordinates to the tail's"""
    C, N, A, V = F
    Ct, Nt = to_tail(C), n_to_tail(N)
    g = SEAM['groove']
    r = np.hypot(Ct[:, 0], Ct[:, 2] - layout.Z4)
    ring = (r > g['bottom_r'] - 0.1) & (r < SPIGOT['r_out'] + 0.1)
    dist = lambda P: np.hypot(to_tail(P)[:, 0], to_tail(P)[:, 2] - layout.Z4)
    rear = ring & (np.abs(Ct[:, 1] - g['y'][1]) < 0.3) & (Nt[:, 1] < -0.9)
    ledge = spot(rear, F, up, dist)
    ledge.update(model_y=round(float(np.average(Ct[rear][:, 1], weights=A[rear])), 2),     # in the tail's own coordinates
                 where='on the tail\'s spigot, the groove\'s wall toward the seam, %.1f mm above the bed in the tail\'s print'
                       % (g['y'][1] - SPIGOT['y0']))
    front = ring & (np.abs(Ct[:, 1] - g['y'][0]) < 0.3) & (Nt[:, 1] > 0.9)
    lip = float(np.average(Ct[front][:, 1], weights=A[front])) - SPIGOT['y0']
    return ledge, lip


def check(key, name, up):
    src = PRINT_SOURCE.get(name, name)
    if bpy.data.objects.get(src) is None:
        raise RuntimeError('print_check: %s is not in the .blend' % src)
    part = load((src,))
    tree = BVHTree.FromBMesh(part)
    hs = [v.co.dot(up) for v in part.verts]; bed = min(hs); height = max(hs) - bed
    i1, i2 = level_axes(up)                        # the footprint's two axes; named x and z below, as TL v2 had them
    xs = [v.co[i1] for v in part.verts]; zs = [v.co[i2] for v in part.verts]
    vol, cg = mass_props(part)
    cg = Vector((cg[i1], cg.y, cg[i2])) if i2 == 1 else cg
    con = [f for f in part.faces if f.normal.dot(up) < -0.99 and f.calc_center_median().dot(up) - bed < 0.3]
    cx = [v.co[i1] for f in con for v in f.verts]; cz = [v.co[i2] for f in con for v in f.verts]
    ax = 1 if abs(up.y) > 0.5 else 2
    r = {'bed_model_' + 'xyz'[ax]: round(bed * up[ax], 3)}  # the model coordinate on the bed along the print axis
    r.update(fit=dict(footprint_mm=[round(max(xs) - min(xs), 1), round(max(zs) - min(zs), 1)], height_mm=round(height, 2),
                      spare_each_side_mm=[round((BED[0] - (max(xs) - min(xs))) / 2, 1), round((BED[1] - (max(zs) - min(zs))) / 2, 1)],
                      spare_height_mm=round(BED[2] - height, 1),
                      fits=max(xs) - min(xs) <= BED[0] and max(zs) - min(zs) <= BED[1] and height <= BED[2]),
             footing=dict(on_bed_cm2=round(sum(f.calc_area() for f in con) / 100, 1),
                          on_bed_x=[round(min(cx), 1), round(max(cx), 1)], on_bed_z=[round(min(cz), 1), round(max(cz), 1)],
                          cg_x=round(cg.x, 1), cg_z=round(cg.z, 1), cg_height_mm=round(mass_props(part)[1].dot(up) - bed, 1),
                          cg_outside_footing_mm=round(max(0.0, min(cz) - cg.z, cg.z - max(cz), min(cx) - cg.x, cg.x - max(cx)), 1)),
             overhangs={})
    if key == 'tail' and abs(r['bed_model_y'] - SPIGOT['y0']) > 1e-3:
        raise RuntimeError('print_check: the tail stands on Y %.3f, not on its spigot\'s front end (Y %.3f)' % (r['bed_model_y'], SPIGOT['y0']))
    bins = dict(ring=0.0, inside45=0.0, other=0.0)
    worst45, other_at = [], []
    pad_walls = (0.0, {})                          # the head's pads' walls at the 30-degree threshold: in all and per pad
    air = in_bubble if key == 'head' else in_tail if key == 'tail' else None
    for label, thr in (('30', 30.0), ('45', 45.0)):
        lim = -math.cos(math.radians(thr))
        tot = dict(from_bed=0.0, over_part=0.0, bridges=0.0, **({'on_support': 0.0, 'pad_walls': 0.0} if key == 'head' else {}),
                   **({'magnet_roofs': 0.0} if key in ROOF_PARTS else {}))
        by_pad = {}
        widest = (0.0, None)                       # the widest bridge but the magnets' roofs, and where
        colv = dict(from_bed=0.0, over_part=0.0)
        tall = dict(from_bed=0.0, over_part=0.0)
        spots = {}
        for f in part.faces:
            d = f.normal.dot(up); c = f.calc_center_median(); h = c.dot(up) - bed
            if d >= lim or h < 0.5:
                continue
            a = f.calc_area()
            if key == 'head' and on_rib_rear_edge(c, f.normal):
                tot['on_support'] += a             # a rib's rear edge: on the snap-off support's tabs, bridged between them
                continue
            if key in ROOF_PARTS and on_roof(c, f.normal) is not None:
                tot['magnet_roofs'] += a           # a magnet pocket's roof: bridged over the magnet after the pause (pause_layer)
                continue
            pw = on_pad_wall(c, f.normal) if key == 'head' else None
            if pw is not None:
                tot['pad_walls'] += a              # a pad's pocket or land wall: a 1 mm step (ruling R27)
                by_pad[pw] = by_pad.get(pw, 0.0) + a
                continue
            hit = tree.ray_cast(c + f.normal * 0.02 - up * 0.02, -up, 2000.0)
            drop = h if hit[0] is None else (c - hit[0]).length
            if hit[0] is not None and drop < 1.0:
                continue                           # the roof of a groove: nothing to support
            longest = max(((f.verts[i].co - f.verts[(i + 1) % 3].co) for i in range(3)), key=lambda e: e.length)
            s = span(tree, c, up, longest)
            inside = air is not None and air(c, f.normal)
            if s is not None and s <= (BRIDGE_MAX_INSIDE if inside and key == 'head' else BRIDGE_MAX):
                tot['bridges'] += a
                if s > widest[0]:
                    widest = (s, [round(c.x, 1), round(c.y, 1), round(c.z, 1)])
                continue
            k = 'from_bed' if hit[0] is None else 'over_part'
            tot[k] += a; colv[k] += a * -d * drop; tall[k] = max(tall[k], drop)
            if air is not None:
                if label == '30':
                    sup = key == 'tail' and abs(c.y - layout.Y_SEAM) < 1.2 and f.normal.y < -0.99   # the tail's seam face
                    if sup:
                        bins['ring'] += a
                    elif not inside:
                        bins['other'] += a
                        other_at.append((round(a, 1), [round(c.x), round(c.y), round(c.z - layout.Z4)]))
                elif inside and d < -math.cos(math.radians(44.5)):   # flatter than 44.5 deg from level
                    bins['inside45'] += a          # 0.5 deg of grace: the seat's run and the bosses' backs are cut at 45.0
                    worst45.append((round(a, 1), [round(c.x), round(c.y), round(c.z - layout.Z4)]))
            cell = (k, round(c.x / 40.0), round(c.y / 40.0), round(c.z / 40.0))   # model X, Y, Z (final review 2026-12-23, M7: the
                                                                                   # height along `up` stood in Y for Z-up parts)
            sp = spots.setdefault(cell, [0.0, 0.0])
            sp[0] += a; sp[1] = max(sp[1], drop)
        big = sorted(spots.items(), key=lambda kv: -kv[1][0])[:10]
        r['overhangs'][label] = dict(
            cm2={k: round(v / 100, 1) for k, v in tot.items()},
            support_column_litres={k: round(v / 1e6, 2) for k, v in colv.items()},
            tallest_mm={k: round(v) for k, v in tall.items()},
            largest_spots=[dict(kind=k[0], x=k[1] * 40, y=k[2] * 40, z=k[3] * 40, cm2=round(v[0] / 100, 1), support_mm=round(v[1])) for k, v in big],
            bridge_max_mm=round(widest[0], 1), bridge_max_at=widest[1])
        if key == 'head' and label == '30':
            pad_walls = (tot['pad_walls'], by_pad)
    if key in ROOF_PARTS:
        r['pause'] = pause_layer(part, tree, up, bed)
    if key == 'head':
        r.update(other_overhang_cm2=round(bins['other'] / 100, 1),
                 pad_walls_cm2=round(pad_walls[0] / 100, 2),
                 pad_walls_by_pad={k: round(v / 100, 2) for k, v in sorted(pad_walls[1].items())},
                 inside_bubble_over_45_cm2=round(bins['inside45'] / 100, 1),
                 inside_bubble_over_45_at=[w for w in sorted(worst45, reverse=True)[:20]],
                 inside_bubble_over_45_cells=cells(worst45), other_overhang_cells=cells(other_at))
    if key == 'tail':
        r.update(seam_ring_overhang_cm2=round(bins['ring'] / 100, 1), other_overhang_cm2=round(bins['other'] / 100, 1),
                 inside_over_45_cm2=round(bins['inside45'] / 100, 1),
                 inside_over_45_at=[w for w in sorted(worst45, reverse=True)[:20]],
                 inside_over_45_cells=cells(worst45), other_overhang_cells=cells(other_at))
    if key in ('head', 'tail', 'seam_test'):
        F = face_arrays(part)
        if key == 'head':
            r['seam_spots'] = dict(countersink_front_crescents=crescents(F, up))
        elif key == 'tail':
            ledge, lip = groove_spots(F, up)
            r['seam_spots'] = dict(groove_rear_ledge=ledge)
            r['front_lip'] = dict(mm=round(lip, 3), where='the spigot\'s plastic in front of the O-ring groove, from Y %.1f (on the bed) '
                                  'to the groove\'s front wall: the thinnest part of the tail (shape audit\'s thin note)' % SPIGOT['y0'])
        else:                                      # the seam test: the head's ring in place, the tail's turned over and moved (build)
            tr = REP['test_pieces']['CH_SeamTest']['tail_ring']
            c2, dx = 2 * tr['turned_about_x_at_y'], tr['moved_x']
            back = lambda P: np.stack([P[:, 0] - dx, c2 - P[:, 1], 2 * layout.Z4 - P[:, 2]], 1)
            turn = lambda N: N * np.array([1.0, -1.0, -1.0])
            # the tail's ring lies beside the head's, along +X: no wider than the seam's outside, 2 mm short of that is its side
            tail_side = F[0][:, 0] > dx - REP['bubble_shape']['seam_outer_d'] / 2 - 2.0
            Ft = tuple(a_[tail_side] for a_ in F)
            Fh = tuple(a_[~tail_side] for a_ in F)
            r['seam_spots'] = dict(groove_rear_ledge=groove_spots(Ft, up, back, turn)[0],
                                   countersink_front_crescents=crescents(Fh, up))
    part.free()
    return r


def pause_layer(part, tree, up, bed):
    """the print's one pause (plan Task 5, review focus 4), on the part's faces: each magnet roof's Y (its faces' area-weighted mean),
    area and span across its pocket (span, from the roof's middle); layer_y, the first roof to begin (nose up, the largest Y), and its
    height above the bed; other_starts, every other face that faces the bed flatter than 45 degrees from level with any part within
    PAUSE_BAND of that height: printed just after the pause, it would start on a layer that cooled and may carry a blob"""
    roofs = {}
    for f in part.faces:
        k = on_roof(f.calc_center_median(), f.normal)
        if k is not None:
            roofs.setdefault(k, []).append(f)
    if not roofs:
        raise RuntimeError('print_check: no magnet roof found in a part that holds the magnets')
    rows = []
    for k, fs in sorted(roofs.items()):
        p = POCKETS[k]
        a = sum(f.calc_area() for f in fs)
        y = sum(f.calc_area() * f.calc_center_median().y for f in fs) / a
        s = span(tree, Vector((p['centre_xz'][0], y, p['centre_xz'][1])), up)
        rows.append(dict(azimuth_deg=p['azimuth_deg'], roof_y=round(y, 4), cm2=round(a / 100, 2), span_mm=None if s is None else round(s, 2)))
    layer = max(r_['roof_y'] for r_ in rows)
    h = Vector((0.0, layer, 0.0)).dot(up) - bed
    mine = {f.index for fs in roofs.values() for f in fs}
    lim = -math.cos(math.radians(45.0))
    starts = []
    for f in part.faces:
        if f.index in mine or f.normal.dot(up) >= lim:
            continue
        hs = [v.co.dot(up) - bed for v in f.verts]
        if min(hs) <= h + PAUSE_BAND and max(hs) >= h - PAUSE_BAND:
            c = f.calc_center_median()
            starts.append(dict(mm2=round(f.calc_area(), 3), deg=round(float(overhang_deg(np.array([tuple(f.normal)]), up)[0]), 1),
                               at=[round(c.x, 1), round(c.y, 2), round(c.z - layout.Z4, 1)], height_mm=[round(min(hs), 2), round(max(hs), 2)]))
    return dict(layer_y=round(layer, 4), height_above_bed_mm=round(h, 3), band_mm=PAUSE_BAND, roofs=rows, other_starts=starts,
                note='pause the print before the first layer above height_above_bed_mm (the bed is the part\'s lowest point, a model Y '
                     'of bed_model_y, so a model Y sits bed_model_y - Y above it); drop the magnets in, then resume (README)')


# ---- the ribs in the nose-up print (P-T2-6): the head cut every half millimetre up from the bed
def mesh_tris(name):
    me = bpy.data.objects[name].data
    me.calc_loop_triangles()
    co = np.empty(3 * len(me.vertices)); me.vertices.foreach_get('co', co)
    ix = np.empty(3 * len(me.loop_triangles), dtype=np.int32); me.loop_triangles.foreach_get('vertices', ix)
    return co.reshape(-1, 3)[ix.reshape(-1, 3)]


CUTS = {}


def cut(T, y):
    """the mesh cut by the plane Y = y: segments (m, 2, 2) in (x, z - Z4); the five ribs share each cut"""
    if round(y, 6) in CUTS:
        return CUTS[round(y, 6)]
    s = T[:, :, 1] - y
    m = (s.min(1) < 0.0) & (s.max(1) > 0.0)
    t, s = T[m], s[m]
    X = np.stack([s[:, i] * s[:, j] < 0.0 for i, j in ((0, 1), (1, 2), (2, 0))], 1)
    P = np.stack([t[:, i] + (t[:, j] - t[:, i]) * (s[:, i] / np.where(X[:, k], s[:, i] - s[:, j], 1.0))[:, None]
                  for k, (i, j) in enumerate(((0, 1), (1, 2), (2, 0)))], 1)
    ok = X.sum(1) == 2
    k = np.argsort(~X[ok], axis=1, kind='stable')[:, :2]
    seg = P[ok][np.arange(int(ok.sum()))[:, None], k]
    CUTS[round(y, 6)] = np.stack([seg[:, :, 0], seg[:, :, 2] - layout.Z4], -1)
    return CUTS[round(y, 6)]


def plastic(seg, o, d):
    """the plastic along the line o + a d in a cut: intervals (a0, a1), outside both ends air; None if the count is odd"""
    nrm = np.array([-d[1], d[0]])
    sp, sq = (seg[:, 0] - o) @ nrm, (seg[:, 1] - o) @ nrm
    m = (sp < 0.0) != (sq < 0.0)
    x = seg[m, 0] + (seg[m, 1] - seg[m, 0]) * (sp[m] / (sp[m] - sq[m]))[:, None]
    a = np.sort((x - o) @ d)
    return None if len(a) % 2 else [(float(a[i]), float(a[i + 1])) for i in range(0, len(a), 2)]


def pieces_along(seg, o, d, lo, hi):
    """the plastic along o + a d in a cut, clipped to lo <= a <= hi: [(a0, a1)], or None if the line meets an odd count"""
    iv = plastic(seg, o, d)
    if iv is None:
        return None
    return [(max(a0, lo), min(a1, hi)) for a0, a1 in iv if a1 > lo and a0 < hi]


def rib_supports():
    """the ribs on their snap-off support (owner 2026-12-23), on the head's print file cut every 0.1 mm up from the bed along each
    rib's mid-plane (r 0 to the socket's bore): the support's foot on the bed; the band where only the tabs cross, their number,
    width and thickness (across the plane, at the middle of the band); and the first cut above it, where the rib runs whole from its
    rear edge's inner end to the bore and on into the ring: it stands on the ring, anchored, from its first layer"""
    sup, rr = REP['rib_support'], REP['cage_ribs']
    T = mesh_tris(PRINT_SOURCE['CH_Head'])
    T = T[(T[:, :, 1].max(1) > rr['rear_y'] - 6.0) & (T[:, :, 1].min(1) < layout.Y_SEAM + 1.0)]
    r_bore = REP['params']['SOCKET_R']
    out = []
    for rb in rr['ribs']:
        th = math.radians(rb['azimuth_deg'])
        V, W = np.array([math.sin(th), -math.cos(th)]), np.array([math.cos(th), math.sin(th)])
        rows = []
        for k in range(400):
            h = 0.05 + 0.1 * k + 0.0007                     # print heights; off the tenths the vertices sit on
            pc = pieces_along(cut(T, layout.Y_SEAM - h), W * 0.0123, V, 0.0, r_bore - 0.2)
            rows.append((h, pc))
            if pc is not None and len(pc) == 1 and pc[0][0] < rb['rear_edge_r'][0] + 0.5 and pc[0][1] > r_bore - 0.3 \
                    and h > sup['tabs_below_seam_face_mm']:
                break
        else:
            raise RuntimeError('print_check: the rib at %.0f deg never runs whole to the bore in the cuts' % rb['azimuth_deg'])
        foot = rows[0][1]
        band = [(h, pc) for h, pc in rows if pc is not None and len(pc) >= 2 and all(a1 - a0 < 3.0 for a0, a1 in pc)]
        if not band or foot is None:
            raise RuntimeError('print_check: no band of tabs under the rib at %.0f deg' % rb['azimuth_deg'])
        hm, pm = band[len(band) // 2]
        seg = cut(T, layout.Y_SEAM - hm)
        thick = [pieces_along(seg, V * (0.5 * (a0 + a1)), W, -3.0, 3.0) for a0, a1 in pm]
        out.append(dict(azimuth_deg=rb['azimuth_deg'], foot_width_mm=round(sum(a1 - a0 for a0, a1 in foot), 2),
                        tabs=len(pm), tab_width_mm=[round(min(a1 - a0 for a0, a1 in pm), 2), round(max(a1 - a0 for a0, a1 in pm), 2)],
                        tab_thickness_mm=round(min(sum(b1 - b0 for b0, b1 in t) for t in thick if t), 2),
                        tabs_only_mm=[round(band[0][0], 2), round(band[-1][0], 2)], rib_whole_at_mm=round(rows[-1][0], 2)))
    return out


out = {k: check(k, n, up) for (k, n, up) in PARTS}
out['head']['rib_supports'] = rib_supports()
out['head']['rib_supports_note'] = ('each rib\'s rear edge stands on the snap-off support: a plate on the bed (foot_width_mm, tied to the '
                                    'other four by a ring), then only the tabs cross the gap (tabs_only_mm, print heights from the bed), '
                                    'and from rib_whole_at_mm the rib runs whole onto the ring. After printing: snip the tabs, lift the '
                                    'support out (README)')
print('PRINT head bins', json.dumps({k: out['head'][k] for k in ('other_overhang_cm2', 'pad_walls_cm2', 'pad_walls_by_pad',
                                                                 'inside_bubble_over_45_cm2')}))
print('PRINT tail bins', json.dumps({k: out['tail'][k] for k in ('seam_ring_overhang_cm2', 'other_overhang_cm2', 'inside_over_45_cm2')}))
json.dump(out, open(os.environ.get('CH_PRINT_CHECK_OUT', os.path.join(HERE, 'closed_head_print_check.json')), 'w'), indent=1)
for k, r in out.items():
    print('PRINT %s fit %s' % (k, json.dumps(r['fit'])))
    print('PRINT %s footing %s' % (k, json.dumps(r['footing'])))
    for label in ('30', '45'):
        o = r['overhangs'][label]
        print('PRINT %s overhang %s deg: cm2 %s | column litres %s | tallest %s' % (k, label, json.dumps(o['cm2']), json.dumps(o['support_column_litres']), json.dumps(o['tallest_mm'])))
        for s_ in o['largest_spots'][:(10 if label == '30' else 0)]:
            print('        ', json.dumps(s_))
    for x in ('seam_spots', 'front_lip', 'other_overhang_cells', 'pause'):
        if x in r:
            print('PRINT %s %s %s' % (k, x, json.dumps(r[x])))
for rb in out['head']['rib_supports']:
    print('PRINT head rib on its support', json.dumps(rb))
