"""audit_closed_head.py - forked from printed-transmission-line-speaker/analysis/audit_tl_v2.py @ 7afe734 (MIT).

Measure and render the built closed head. READ-ONLY: never saves the .blend.

Run from head/:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b closed_head.blend --python analysis/audit_closed_head.py

Reads closed_head_report.json (written by build_closed_head.py), adds an "audit" block to it, and writes pictures into
renders/.
Checks: closed meshes, bed fit in the print orientation, the Q front against q_profile (rays square to it, 72 azimuths x 20
points; writes max_dev_mm into the report's q_front block) and the wall where Q's back meets the bubble (min_wall_at_meet_mm),
the closed bubble, the woofer and the driver. TL v2's air-path stations, clearances between its parts and its line estimate
are gone with its body and cap; the flower's waveguide check went with the flower (Q head, 2026-12-24).
"""
import bpy, bmesh, sys, os, json, math
from math import pi, sin, cos
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import numpy as np                  # noqa: E402
import es_profile as es             # the driver's face and the ring: the definitions the build also reads
import q_profile as qp              # the Q front: the one definition the build also reads
import layout                       # the cut to the box (layout.in_cut_tool)
import bubble                       # the 0.75 teardrop, revision 2026-12-22
REP = os.path.join(HERE, 'closed_head_report.json')
OUT = os.path.join(HERE, 'renders')
os.makedirs(OUT, exist_ok=True)
rep = json.load(open(REP))
BED = (420.0, 420.0, 500.0)
MAXFOOT, MAXH = 418.0, 495.0
PARTS = {'head': 'CH_Head'}
ON_HEAD = ('CH_Ring',)           # pictures only: shown, hidden and cut together with the head


def bm_of(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world)
    return bm


audit = {'parts': {}, 'problems': []}
obs = {k: bpy.data.objects[v] for k, v in PARTS.items()}
bvh = {}
for k, ob in obs.items():
    bm = bm_of(ob)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    ext = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    # print orientation: Y vertical (footprint X x Z)
    fits = ext[0] <= MAXFOOT and ext[2] <= MAXFOOT and ext[1] <= MAXH
    audit['parts'][k] = dict(object=ob.name, nonmanifold=nm, plastic_cm3=round(bm.calc_volume(signed=True) / 1000, 1),
                             extent_x=round(ext[0], 1), extent_y=round(ext[1], 1), extent_z=round(ext[2], 1),
                             print='Y vertical: footprint X x Z, height Y', fits_bed=fits,
                             bbox=[round(v, 1) for v in (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))])
    if nm:
        audit['problems'].append('%s: %d non-manifold edges' % (k, nm))
    if not fits:
        audit['problems'].append('%s does not fit the bed: %s' % (k, [round(e, 1) for e in ext]))
    bvh[k] = BVHTree.FromBMesh(bm, epsilon=0.0)
    bm.free()

# ---- Q's front (spec check 1): the built front against q_profile, square to it. 72 azimuths (5 degrees), 20 points each, evenly
# along the meridian's front from 0.5 mm outside the seam (r 82) to 0.5 mm short of the widest point: a ray from 5 mm in front of the
# point back along the front's normal must meet the head 5 mm out, within 0.2 mm. Left out: the head's alignment mark (a groove on
# purpose, from the ring's report) and what the cut to the box took (points within 0.5 mm of its tool).
Z4 = rep['params']['Z4']
QF = rep['q_front']
HEAD_MARKS = [m for m in rep['ring']['marks'] if m['part'] == 'CH_Head']


def in_mark(r, th):
    """does (r, th) fall in the head's alignment mark (0.1 mm margin)? th from straight down, as the build's azimuths"""
    for m in HEAD_MARKS:
        off = abs((math.degrees(th) - m['az'] + 180.0) % 360.0 - 180.0) * pi / 180.0 * r
        if m['r'][0] - 0.1 <= r <= m['r'][1] + 0.1 and off <= m['w'] / 2 + 0.1:
            return True
    return False


def meridian(th, r, y, z0=None):
    """the point at (r, y) on the meridian th (from straight down, the build's convention); z0=0: the direction (r, y) there"""
    return Vector((r * sin(th), y, (Z4 if z0 is None else z0) - r * cos(th)))


def along(curve, n, s0, s1):
    """n points evenly along the polyline curve (rows (r, y)) from arc length s0 to s1 from its start; with unit normals, the
    curve's tangent turned to the right (towards the air, for a front from the seam outwards)"""
    seg = np.hypot(*np.diff(curve, axis=0).T)
    s = np.r_[0.0, np.cumsum(seg)]
    t = np.linspace(s0, s[-1] - s1, n)
    P = np.c_[np.interp(t, s, curve[:, 0]), np.interp(t, s, curve[:, 1])]
    T = np.c_[np.interp(t + 0.05, s, curve[:, 0]) - np.interp(t - 0.05, s, curve[:, 0]),
              np.interp(t + 0.05, s, curve[:, 1]) - np.interp(t - 0.05, s, curve[:, 1])]
    T /= np.hypot(T[:, 0], T[:, 1])[:, None]
    return P, np.c_[T[:, 1], -T[:, 0]]


qf_rays, qf_skipped, qf_miss, qf_worst = 0, dict(mark=0, cut=0), [], (0.0, None)
for k in range(72):
    th = 2 * pi * k / 72
    front = qp.profile(th, 400, 50)[0]                     # (r, y) from the seam to the widest point
    P2, N2 = along(front, 20, 0.5, 0.5)
    for (r, y), (nr, ny) in zip(P2, N2):
        p = meridian(th, r, y)
        n = meridian(th, nr, ny, 0.0).normalized()                         # into the air
        if in_mark(r, th):
            qf_skipped['mark'] += 1
            continue
        if layout.in_cut_tool(np.array([p[:], (p + n * 5.0)[:]]), -0.5).any():
            qf_skipped['cut'] += 1
            continue
        # 1 um to the side, as the bubble's rays: a ray in a meridian of the head's columns slipped between their triangles at 270
        # degrees (19 misses with the surface within 0.008 mm, first Q build, 2026-12-25)
        h = bvh['head'].ray_cast(p + n * 5.0 + Vector((cos(th), 0.0, sin(th))) * 1e-3, -n, 10.0)
        qf_rays += 1
        if h[0] is None:
            qf_miss.append([round(math.degrees(th), 1), round(float(r), 1)])
            continue
        dev = abs(h[3] - 5.0)
        if dev > qf_worst[0]:
            qf_worst = (dev, [round(math.degrees(th), 1), round(float(r), 1), round(float(y), 2)])
QF.update(max_dev_mm=round(qf_worst[0], 3), max_dev_at_deg_r_y=qf_worst[1], dev_rays=qf_rays, dev_skipped=qf_skipped, dev_misses=len(qf_miss),
          dev_miss_at_deg_r=qf_miss[:20])
if qf_miss or qf_worst[0] > 0.2:
    audit['problems'].append('Q front: %d rays miss it, the worst lies %.3f mm off q_profile at %s' % (len(qf_miss), qf_worst[0], qf_worst[1]))

# ---- the wall where Q's back meets the bubble (review focus 3): from 16 mm before the crease (q_profile.meet_y) along the profile to the
# back's end on the bubble, 9 points at each of 72 azimuths, a ray square to the outside into the plastic: the wall is how far it runs
# before it comes out into air. Counted only where it comes out on the bubble's inside (within 0.5 mm of bubble.inner_r; elsewhere it
# runs into a pocket on purpose, a pipe's bore or the seat), and not where the cut to the box took the outside.
mw_min, mw_at, mw_rays, mw_other = 99.0, None, 0, 0
for k in range(72):
    th = 2 * pi * k / 72
    back = qp.profile(th, 64, 400)[1]                      # (r, y) from the widest point to the back's end on the bubble
    seg = np.hypot(*np.diff(back, axis=0).T); s = np.r_[0.0, np.cumsum(seg)]
    i_meet = int(np.argmin(np.abs(back[:, 1] - qp.meet_y(th))))          # Y rises all along the back
    P2, N2 = along(back, 9, max(0.0, s[i_meet] - 16.0), 0.0)
    for (r, y), (nr, ny) in zip(P2, N2):
        p = meridian(th, r, y)
        n = -meridian(th, nr, ny, 0.0).normalized()                        # the curve's right-hand normal points into the air
        if layout.in_cut_tool(np.array([p[:]]), -0.5).any():
            continue
        h1 = bvh['head'].ray_cast(p - n * 1.0, n, 3.0)       # the outside, from 1 mm out
        if h1[0] is None:
            continue
        h2 = bvh['head'].ray_cast(h1[0] + n * 1e-3, n, 400.0)
        if h2[0] is None:
            continue
        q = h2[0]
        if abs(math.hypot(q.x, q.z - Z4) - bubble.inner_r(q.y)) > 0.5:
            mw_other += 1
            continue
        mw_rays += 1
        w = h2[3] + 1e-3
        if w < mw_min:
            mw_min, mw_at = w, [round(math.degrees(th), 1), round(float(r), 1), round(float(y), 1)]
QF.update(min_wall_at_meet_mm=round(mw_min, 2), min_wall_at_deg_r_y=mw_at, wall_rays=mw_rays, wall_rays_into_other_air=mw_other)
if mw_min < 2.4:
    audit['problems'].append('Q back: only %.2f mm of wall where it meets the bubble, at %s' % (mw_min, mw_at))
print('AUDIT q_front', json.dumps(QF))

# ---- the closed bubble (plan Task 8): rays every 5 mm from Y -80 to the tail's inner tip, 72 round the axis, outwards through
# head and tail together. Each starts 4 mm inside the bubble's inner wall (bubble.inner_r, clipped flat at the inner floor), so the
# wool holder's bars and hoops are passed. Each must cross exactly one plastic interval and then nothing more, unless the air it
# passes after the wall is a pocket made on purpose or the open air round the head (open_air); a ray that crosses none is an
# escape (a leak). A ray that starts inside a fin or a hook drops that piece first. The thinnest interval is recorded, rays
# through the seam (socket, spigot and their joint, from 2 mm ahead of the socket to 2 mm behind the seam) left out of it (and, until
# the Q head, the magnet pockets' channels). In the socket and the tail the rays start 4 mm inside the spigot's bore (Task 3, M2), so they cross the
# spigot, the socket and the gap between; one more section, through the O-ring's groove, crosses the groove too. Where a front
# foot's scoop dents the lower flank (head revision, Task 4), the rays start 4 mm inside the scoop's inner wall.
tail = bpy.data.objects['CH_Tail']
bm = bm_of(tail); bvh['tail'] = BVHTree.FromBMesh(bm, epsilon=0.0); bm.free()
Y_SEAM = rep['params']['Y_SEAM']
TIP_IN = bubble.tip()['inner_end_y']
SOCKET_Y0 = Y_SEAM - layout.SOCKET_L                             # the socket's front face, where the spigot's end sits
SPIGOT_R_IN = bubble.inner_r(Y_SEAM) - layout.SEAM_CLEAR - layout.SPIGOT_T
SEAM_Y = (SOCKET_Y0 - 2.0, Y_SEAM + 2.0)                         # the socket, the spigot, and the seam at 110


SCOOPS = rep['scoops']


def scoop_inner_r(y, th, r_max):
    """distance from the axis, along th from straight down, to a front foot's scoop's inner wall at y, where that is nearer than
    r_max (else r_max): the wall is the build's (layout.scoop_x, off by the report's wall_mm); along the ray |x| grows and the
    wall's |x| does not, so the crossing is found by halving"""
    s_, c_ = math.sin(th), math.cos(th)
    for xs, ys in SCOOPS['feet']:                                 # each front foot's stud (not xf: the scoop's face, Task 4 review, M7)
        if s_ * xs <= 0.0 or c_ <= 0.0:
            continue
        def past(r):
            return r * abs(s_) >= layout.scoop_x(SCOOPS['face_x'], ys, y, Z4 - r * c_, SCOOPS['wall_mm'])
        if past(r_max):
            lo, hi = 0.0, r_max
            for _ in range(40):
                lo, hi = (lo, (lo + hi) / 2) if past((lo + hi) / 2) else ((lo + hi) / 2, hi)
            r_max = hi
    return r_max


def inner_at(y, th):
    """distance from the axis to the part's inner wall at y, along the direction th from straight down: the bubble's, from the
    socket's front face on the spigot's bore where that is further in, and the scoops' inner walls where they dent it"""
    r = bubble.inner_r(y) if y < SOCKET_Y0 else min(bubble.inner_r(y), SPIGOT_R_IN)
    r = scoop_inner_r(y, th, r)
    return min(r, layout.FLOOR_IN_DROP / math.cos(th)) if math.cos(th) > 1e-9 else r


def crossings(o, d):
    """(distance, entering?) of every surface the ray from o along d meets, head and tail together, in order. Two hits of the
    same sense less than 0.05 mm apart are one surface met twice (2026-12-22: a wool fin's face at Y 75, hit at 0.105 and
    0.115 mm, an exit and an exit): the earlier entry and the later exit are kept, so the pairs below stay in step"""
    out = []
    for t in (bvh['head'], bvh['tail']):
        q, s = Vector(o), 0.0
        for _ in range(60):
            h = t.ray_cast(q, d, 600.0)
            if h[0] is None:
                break
            s += h[3]; out.append((s, h[1].dot(d) < 0.0))
            q = h[0] + d * 1e-3; s += 1e-3
    out.sort()
    merged = []
    for c_ in out:
        if merged and merged[-1][1] == c_[1] and c_[0] - merged[-1][0] < 0.05:
            if not c_[1]:
                merged[-1] = c_                   # exit, exit: the solid runs to the later one
            continue                              # entry, entry: it began at the earlier one
        merged.append(c_)
    return merged


DIRS = [Vector((i, j, k)).normalized() for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]


def open_air(p):
    """True if a straight line from p in one of 26 directions meets neither part: p lies in the air round the head, not in a
    void inside it (a sealed void is closed on every side). Since the bubble shrank (2026-12-22) a ray out through its wall can
    pass such air and meet the head again: Q's petal backs, which stand out over the bubble before they close on it, and, below
    the flat underside, the faces the head keeps over the box's corner cuts"""
    return any(all(t.ray_cast(p, d_, 2000.0)[0] is None for t in (bvh['head'], bvh['tail'])) for d_ in DIRS)


# the cable pipes (head revision, Task 5): each bore, from the report. A head built before them has none
CABLES = rep['cable']['pipe_list'] if 'cable' in rep else []
CABLE_NEAR = 3.0                 # a point this near a pipe's bore is in the pipe's boss (its wall is 2.5) or in the bore itself


def to_cable(p):
    """distance from p to the nearest cable pipe's bore: the build's oval prism (bore_l_mm x bore_w_mm, its long side along
    long_side, across along across) from its inner end to its mouth along the axis (bore_t, from the foot); 0 inside it"""
    best = 99.0
    for c in CABLES:
        v = p - Vector(c['foot_xyz'])
        t = v.dot(Vector(c['axis']))
        a, r = (c['bore_l_mm'] - c['bore_w_mm']) / 2, c['bore_w_mm'] / 2
        side = max(math.hypot(max(abs(v.dot(Vector(c['long_side']))) - a, 0.0), v.dot(Vector(c['across']))) - r, 0.0)
        best = min(best, math.hypot(side, max(c['bore_t'][0] - t, 0.0, t - c['bore_t'][1])))
    return best


# the seam screws' holes (Task 3): each axis from the report, from 3 mm outside the surface to the insert hole's end. A ray from the
# bubble meets the tail's insert boss first and the wall only past the hole: a late wall there is on purpose (M1 below)
SCREWS = [(Vector(q['p_xyz']), Vector(q['axis']), q['t_end']) for q in rep['seam']['built']['screws']]
SCREW_NEAR = 2.5 + 0.5           # the insert hole's radius (HOLE_R), and 0.5


def to_screw_hole(p):
    """distance from p to the nearest seam screw's axis, between 3 mm outside the surface and its insert hole's end"""
    best = 99.0
    for P, a, t_end in SCREWS:
        t = max(-3.0, min(t_end, (p - P).dot(a)))
        best = min(best, (p - P - a * t).length)
    return best


def late_on_purpose(p):
    """why a ray may meet the wall late, or not at all, p in the air before it: a cable pipe's bore or a seam screw's hole"""
    return 'cable' if to_cable(p) <= CABLE_NEAR else ('seam_screw' if to_screw_hole(p) <= SCREW_NEAR else None)


def in_feature(p):
    """places where the wall holds something on purpose (each with 2 mm to spare): the cable pipes (their bores and the bosses round
    them: within CABLE_NEAR of a bore, not 3 mm of its axis, as the plan had it: the bore itself reaches 4.35 mm from its axis along
    its long side) and the seam (the head's socket, the tail's spigot in it and the joint between them)"""
    if to_cable(p) <= CABLE_NEAR:
        return 'cable'
    if SEAM_Y[0] < p.y <= SEAM_Y[1]:             # strictly behind its front end: the section at 80 is plain wall (Task 3 review, M1)
        return 'seam'
    return None


# the engraved stripe along the spine (build: engrave): 1 mm of the 6 mm wall, by design; its own check holds the floor at 4.5 mm
ORN = rep['ornament']
STRIPE_HW = max(v['width_mm'] for k, v in ORN.items() if k.startswith('stripe_')) / 2 + 1.0
STRIPE_Y = (ORN['stripe_head']['from_yz'][0] - 2.0, ORN.get('stripe_tail', ORN['stripe_head'])['to_yz'][0] + 2.0)


def in_stripe(p):
    return abs(p.x) <= STRIPE_HW and p.z > Z4 and STRIPE_Y[0] <= p.y <= STRIPE_Y[1]


rays, escapes, multi, inside_parts, wall_min, wall_at = 0, [], [], 0, 99.0, None
explained = {}
WALL_START_MAX = 5.0             # mm from the ray's start: the inner wall's place is 4.0 out (Task 4 review, M1)
late, late_why, start_max = [], {}, 0.0
stripe_min, stripe_at = 99.0, None
SECTIONS = sorted({-80.0 + 5.0 * i for i in range(int((TIP_IN - 2.0 + 80.0) // 5.0) + 1)} | {layout.ORING_Y})
for y in SECTIONS:
    # the section on the seam itself runs 0.5 mm behind it, in the tail: a ray in the plane where the head's and the tail's seam
    # faces lie against each other grazes both
    ys = y + 0.5 if abs(y - Y_SEAM) < 1e-6 else y
    for k in range(72):
        th = 2 * pi * k / 72
        d = Vector((sin(th), 0.0, -cos(th)))
        r0 = inner_at(ys, th) - 4.0
        if r0 <= 1.0:
            continue
        # 1 um to the side: a ray exactly along a vertex line of the revolve (90 deg) slips between its triangles
        o = Vector((0.0, ys, Z4)) + d * r0 + Vector((d.z, 0.0, -d.x)) * 1e-3
        rays += 1
        c = crossings(o, d)
        if c and not c[0][1]:                    # began inside a part standing on the wall (fin, hook): it starts at 0
            c = [(0.0, True)] + c
        iv = [(c[i][0], c[i + 1][0]) for i in range(0, len(c) - 1, 2) if c[i][1] and not c[i + 1][1]]
        # the wall is the first interval that reaches past the inner wall's place (4 mm out); the ones before it stand
        # inside the bubble (the wool holder's bars, hooks and hoops, the wool fins) and are left out
        wi = next((i for i, q in enumerate(iv) if q[1] > 3.9), None)
        if wi is None:
            why = late_on_purpose(o + d * 4.0)                      # the wall's place lies in a cable pipe's bore: an opening
            if why == 'cable':
                late_why['cable'] = late_why.get('cable', 0) + 1
            else:
                escapes.append([round(ys, 1), round(math.degrees(th), 1)])
            continue
        inside_parts += wi
        wall, after = iv[wi], iv[wi + 1:]
        # the wall must also begin where the inner wall is: behind a hole in it the first interval past 3.9 mm would be something
        # else, the plate or a boss (Task 4 review, M1); unless the air before it is a cable pipe's bore or a seam screw's hole
        start_max = max(start_max, wall[0])
        if wall[0] > WALL_START_MAX:
            why = late_on_purpose(o + d * ((4.0 + wall[0]) / 2))
            if why:
                late_why[why] = late_why.get(why, 0) + 1
            else:
                late.append([round(ys, 1), round(math.degrees(th), 1), round(wall[0], 2)])
        for (a_, b_), (c_, _) in zip([wall] + after, after):          # each air gap behind the wall must be a pocket on purpose
            q = o + d * ((b_ + c_) / 2)
            w_ = in_feature(q) or ('ornament' if in_stripe(q) and c[-1][0] - b_ <= 1.6 else None) or ('open_air' if open_air(q) else None)
            if w_ is None:
                multi.append([round(ys, 1), round(math.degrees(th), 1), [round(q.x, 1), round(q.y, 1), round(q.z, 1)],
                              round(math.hypot(q.x, q.z - Z4), 1), round(c_ - b_, 1)])
            else:
                explained[w_] = explained.get(w_, 0) + 1
        p_in, p_out = o + d * wall[0], o + d * wall[1]
        if after or in_feature(p_in) or in_feature(p_out):
            continue                              # the wall's thickness there includes a pocket on purpose
        t_ = wall[1] - max(wall[0], 4.0)
        if in_stripe(p_out):
            if t_ < stripe_min:
                stripe_min, stripe_at = t_, [round(p_out.x, 1), round(p_out.y, 1), round(p_out.z, 1)]
            continue
        if t_ < wall_min:
            wall_min, wall_at = t_, [round(p_in.x, 1), round(p_in.y, 1), round(p_in.z, 1)]
audit['bubble_rays'] = dict(sections=len(SECTIONS), rays=rays, escapes=len(escapes), escape_at=escapes[:20],
                            more_than_one_interval=len(multi), multi_at=multi[:40], pockets_crossed_on_purpose=explained,
                            parts_inside_passed=inside_parts, wall_min_mm=round(wall_min, 2), wall_min_at=wall_at,
                            under_stripe_min_mm=round(stripe_min, 2), under_stripe_at=stripe_at,
                            wall_start_max_mm=round(start_max, 3), wall_start_limit_mm=WALL_START_MAX, wall_starts_late=len(late),
                            wall_late_at=late[:20], wall_late_or_missing_on_purpose=late_why)
if escapes:
    audit['problems'].append('bubble: %d rays escape, first at %s' % (len(escapes), escapes[:3]))
if late:
    audit['problems'].append('bubble: %d rays meet the wall more than %.1f mm out (a hole in it?), first at %s' % (len(late), WALL_START_MAX, late[:3]))
if multi:
    audit['problems'].append('bubble: %d rays cross more than one plastic interval, first at %s' % (len(multi), multi[:3]))

# ---- the woofer (plan Task 8): the head's plastic must stay clear of the woofer's frame, seen from the front
hv = [v.co for v in obs['head'].data.vertices]
cw = min(hv, key=lambda v: math.hypot(v.x, v.z - layout.WOOFER_Z))
audit['woofer'] = dict(clear_mm=round(math.hypot(cw.x, cw.z - layout.WOOFER_Z) - layout.WOOFER_FRAME_R, 2),
                       at=[round(cw.x, 1), round(cw.y, 1), round(cw.z, 1)], frame_r=layout.WOOFER_FRAME_R, woofer_z=round(layout.WOOFER_Z, 2))
if audit['woofer']['clear_mm'] < 3.0:
    audit['problems'].append('woofer: the head comes %.1f mm from its frame' % audit['woofer']['clear_mm'])

# ---- the driver (design 2026-12-22, §1 and check 3): air round the basket and the motor. Radial rays from their outlines, every
# 1 mm along the axis and every 2 deg round it, out to the bubble's wall: the first interval that reaches the wall's place (bubble.inner_r
# with the floor clip, less 0.1), with anything joined to it. Pieces standing free in the air before it (the cage's hooks) are
# reported apart. Outlines: the motor Ø102 x 34 and the basket Ø112 (design 2026-12-18), placed along the axis by the SICA sheet's
# depths behind the flange's front (analysis/driver_depths.json). The basket is measured from the bubble's start (bubble.Y_ANCHOR):
# ahead of it it passes the seat ring's Ø114 cut-out, SICA's own.
DRV = json.load(open(os.path.join(HERE, '..', 'analysis', 'driver_depths.json'), encoding='utf-8'))['Z002810_LF']
BASKET_R, MOTOR_R = 112.0 / 2, 102.0 / 2
Y_MOTOR0 = es.DRIVER_FRONT_Y + DRV['motor_front_mm_behind_flange_front']
Y_MOTOR1 = Y_MOTOR0 + DRV['front_plate_thickness_mm'] + DRV['magnet_thickness_mm'] + DRV['back_plate_thickness_mm']


def driver_gaps(r_from, y0, y1):
    """least distance (and where) from the outline r_from, Y y0 to y1, to the wall and to the nearest free-standing piece"""
    wall, piece = (99.0, None), (99.0, None)
    for yy in [y0 + i * 1.0 for i in range(int((y1 - y0) // 1.0) + 1)] + [y1]:
        for k in range(180):
            th = 2 * pi * k / 180
            d = Vector((sin(th), 0.0, -cos(th)))
            o = Vector((0.0, yy, Z4)) + d * r_from + Vector((d.z, 0.0, -d.x)) * 1e-3
            q, s_, hits = o.copy(), 0.0, []
            for _ in range(40):
                h = bvh['head'].ray_cast(q, d, 300.0)
                if h[0] is None:
                    break
                s_ += h[3]; hits.append((s_, h[1].dot(d) < 0.0))
                q = h[0] + d * 1e-3; s_ += 1e-3
            iv = [(hits[i][0], hits[i + 1][0]) for i in range(0, len(hits) - 1, 2) if hits[i][1] and not hits[i + 1][1]]
            reach = inner_at(yy, th) - r_from - 0.1
            wi = next((i for i, q_ in enumerate(iv) if q_[1] > reach), None)
            if wi is None:
                raise RuntimeError('driver audit: no wall at y %.1f, %.0f deg' % (yy, math.degrees(th)))
            at = [round(yy, 1), round(math.degrees(th), 1)]
            if iv[wi][0] < wall[0]:
                wall = (iv[wi][0], at)
            if wi and iv[0][0] < piece[0]:
                piece = (iv[0][0], at)
    return wall, piece


bw, bp = driver_gaps(BASKET_R, bubble.Y_ANCHOR, Y_MOTOR0)
mw, mp = driver_gaps(MOTOR_R, Y_MOTOR0, Y_MOTOR1)
audit['driver'] = dict(basket_mm=round(bw[0], 2), basket_at=bw[1], motor_mm=round(mw[0], 2), motor_at=mw[1],
                       free_pieces_mm=dict(basket=round(bp[0], 2), basket_at=bp[1], motor=round(mp[0], 2), motor_at=mp[1]),
                       basket=dict(r=BASKET_R, y=[bubble.Y_ANCHOR, round(Y_MOTOR0, 2)]), motor=dict(r=MOTOR_R, y=[round(Y_MOTOR0, 2), round(Y_MOTOR1, 2)]),
                       wanted_mm=dict(basket=13.0, motor=20.0))
if bw[0] < 13.0 or mw[0] < 20.0:
    audit['problems'].append('driver: %.1f mm of air round the basket (13 wanted), %.1f round the motor (20 wanted)' % (bw[0], mw[0]))
print('AUDIT bubble_rays', json.dumps(audit['bubble_rays']))
print('AUDIT woofer', json.dumps(audit['woofer']))
print('AUDIT driver', json.dumps(audit['driver']))

# ---- renders (workbench, orthographic)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
for _p in sc.render.bl_rna.properties:                 # no per-run metadata in the PNGs (ruling T7-q4): the date, times and the
    if _p.identifier.startswith('use_stamp'):          # .blend's path changed from run to run and clone to clone; a re-render of
        setattr(sc.render, _p.identifier, False)       # the same model is the same file
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_xray = False
cols = {'head': (0.80, 0.80, 0.84, 1), 'CH_Ring': (0.62, 0.64, 0.72, 1)}
riders = [bpy.data.objects[n] for n in ON_HEAD]
pics = dict(obs, **{o.name: o for o in riders})   # everything the pictures show
for k, ob in pics.items():
    ob.color = cols[k]


def show_head(on):
    for o in [obs['head']] + riders:
        o.hide_render = not on


cam_d = bpy.data.cameras.new('audit_cam'); cam = bpy.data.objects.new('audit_cam', cam_d); sc.collection.objects.link(cam)
cam_d.type = 'ORTHO'; cam_d.clip_start = 1.0; cam_d.clip_end = 20000.0
sc.camera = cam
sc.render.image_settings.file_format = 'PNG'
sc.render.film_transparent = False
ctr = Vector((0.0, 10.0, rep['params']['Z4']))      # middle of the head


def shoot(name, direction, scale=620.0, res=(900, 900), target=ctr):
    d = Vector(direction).normalized()
    cam.location = target + d * 4000.0
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam_d.ortho_scale = scale
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)


# the head alone, with its ring and its tail, in all the pictures from here on (the cable guide comes back for 37 and 38): the
# drilling guide and the cable guide lie on the bare box top. Until 2026-12-23 the drilling guide stood in these pictures round the
# base plate, its two ribs out to the old cable holes' pilots like two small legs behind the plate (the owner asked that day about
# "the little two legs that protrude rearwards"; which parts they meant is asked)
for _n in ('CH_DrillGuide', 'CH_CableGuide'):
    if _n in bpy.data.objects:
        bpy.data.objects[_n].hide_render = True
shoot('01_side_left', (-1, 0, 0))
shoot('02_front', (0, -1, 0))
shoot('03_rear', (0, 1, 0))
shoot('04_three_quarter', (-1, -1.2, 0.6), scale=700.0)
shoot('05_three_quarter_rear', (1, 1.2, 0.5), scale=700.0)
shoot('06_top', (0, 0, 1))
shoot('09_underside', (0.0, 0.2, -1), scale=700.0)      # 2026-12-18: floor, lands, front face (closed head)
# 2026-12-23 (owner: "gel pads for the front facing waveguide, where are the place holders? can't see them"): the faces that rest on
# the box, seen from behind and below, with cavity shading so the pads' pockets show (the lowest magnet's film went with the Q head)
sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 1.5; sh.cavity_valley_factor = 2.0
shoot('10_box_side_from_behind_below', (0.3, 1.0, -0.3), scale=430.0, res=(1100, 800),
      target=Vector((0.0, -100.0, rep['params']['Z4'] - 115.0)))
sh.show_cavity = False
# sections: keep the -X half of copies, look from +X; the second between the ribs (x = 26)
for name, x0 in (('07_section_centre', 0.6), ('12_section_x26', 26.0)):
    halves = []
    for k, ob in pics.items():
        bm = bm_of(ob)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x0, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
        me = bpy.data.meshes.new('sec_' + k); bm.to_mesh(me); bm.free()
        h = bpy.data.objects.new('sec_' + k, me); sc.collection.objects.link(h); h.color = cols[k]
        halves.append(h); ob.hide_render = True
    shoot(name, (1, 0, 0), res=(1100, 1100))
    if x0 < 1.0:
        shoot('08_section_three_quarter', (1, -0.9, 0.45), scale=700.0, res=(1100, 1100))
    for h in halves:
        bpy.data.objects.remove(h)
    for ob in pics.values():
        ob.hide_render = False
for o in pics.values():
    o.hide_render = o not in riders
shoot('11_part_ring', (-0.35, -1.0, 0.55), scale=230.0, target=Vector((0.0, -125.0, rep['params']['Z4'])))     # the ring alone, in place
for o in pics.values():
    o.hide_render = False
shoot('23_driver_ring_from_front', (-0.3, -1, 0.15), scale=240.0, target=Vector((0.0, -105.0, rep['params']['Z4'])))
shoot('33_head_cone_from_rear_side', (1, 0.9, 0.35), scale=640.0, target=Vector((0.0, -40.0, rep['params']['Z4'])))


# ---- the ribs' snap-off support and the tail's fins (owner 2026-12-23: every feature gets a picture). 39: a cut through the top rib
# (its plane is X = 0), the support orange: the rib's rear edge, the tabs across the gap, the plate below. 40: the head with its
# support, from behind, into the joint opening. 41: the tail cut level with the top face of its fin at 180 degrees (that fin lies
# flat, on the -X side), seen from above: the fin face-on with its eye, the fin at 300 degrees below it
def section_copy(ob, x0, colour, normal=(1, 0, 0)):
    bm = bm_of(ob)
    co = tuple(x0 * n_ for n_ in normal) if normal == (1, 0, 0) else x0
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=normal, clear_outer=True)
    me = bpy.data.meshes.new('sec2_' + ob.name); bm.to_mesh(me); bm.free()
    h = bpy.data.objects.new('sec2_' + ob.name, me); sc.collection.objects.link(h); h.color = colour
    return h


z4 = rep['params']['Z4']
sup = bpy.data.objects['CH_HeadSupport']
SUP_COL = (0.95, 0.5, 0.1, 1.0)
was_r = {o.name: o.hide_render for o in sc.objects}
for o in sc.objects:
    o.hide_render = True
secs = [section_copy(obs['head'], 0.05, cols['head']), section_copy(sup, 0.05, SUP_COL)]
shoot('39_rib_support_section', (1, 0, 0), scale=80.0, res=(1000, 1000), target=Vector((0.0, 93.0, z4 + 45.0)))
for h in secs:
    bpy.data.objects.remove(h)
obs['head'].hide_render = False; sup.hide_render = False; sup.color = SUP_COL
shoot('40_rib_support_from_behind', (0.35, 1.0, 0.55), scale=200.0, res=(1000, 1000), target=Vector((0.0, 100.0, z4)))
obs['head'].hide_render = True; sup.hide_render = True
secs = [section_copy(bpy.data.objects['CH_Tail'], (0.0, 0.0, z4 + 0.5 * rep['wool']['t_mm'] + 0.1), (0.72, 0.76, 0.84, 1), (0, 0, 1))]
shoot('41_tail_fins', (0.15, -0.25, 1.0), scale=170.0, res=(1000, 1000), target=Vector((-20.0, 150.0, z4)))
for h in secs:
    bpy.data.objects.remove(h)
for o in sc.objects:
    o.hide_render = was_r.get(o.name, True)


# ---- the box and the feet's hardware, for the pictures only (head revision, Task 7): the box at its design size, and on each
# stud (layout.STUDS) the rubber washer, the steel washer and the nut on the plate's top, as the design stacks them
def block_ob(name, lo, hi, colour):
    vs = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.color = colour
    return ob


def cut_corners(ob, w=layout.BOX_W):
    """the box's two upper front corner cuts (spec 2026-12-24, section 6) on a picture's block: the corner beyond each of
    layout.corner_cut's planes taken off and the cut face closed, the plane that box/build_box.py's corner_cutter takes off the panels"""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for side in (-1, 1):
        n, d = layout.corner_cut(side, w)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=tuple(float(c) * d for c in n),
                               plane_no=tuple(float(c) for c in n), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return ob


def ring_ob(name, c, r_out, r_in, y0, y1, colour, n=96):
    bm = bmesh.new()
    rings_ = [[bm.verts.new((c[0] + r * cos(2 * pi * k / n), y, c[1] + r * sin(2 * pi * k / n))) for k in range(n)]
              for (r, y) in ((r_out, y0), (r_out, y1), (r_in, y1), (r_in, y0))]
    for a_ in range(4):
        b_ = (a_ + 1) % 4
        for k in range(n):
            bm.faces.new((rings_[a_][k], rings_[a_][(k + 1) % n], rings_[b_][(k + 1) % n], rings_[b_][k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.color = colour
    return ob


def post_ob(name, x, y, z0, z1, r, colour, n=24):
    """an upright cylinder (n = 6: a hex nut, r its corners' radius)"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=z1 - z0,
                          matrix=Matrix.Translation((x, y, 0.5 * (z0 + z1))))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.color = colour
    return ob


z4 = rep['params']['Z4']
hw = layout.BOX_W / 2
scene_extra = [cut_corners(block_ob('pic_box', (-hw, layout.BAFFLE_Y, layout.BOX_TOP_Z - 450.0),
                                    (hw, layout.box_back_y(), layout.BOX_TOP_Z), (0.86, 0.86, 0.86, 1))),
               ring_ob('pic_woofer_frame', (0.0, layout.WOOFER_Z), layout.WOOFER_FRAME_R, 102.5, layout.BAFFLE_Y - 8.5,
                       layout.BAFFLE_Y + 0.5, (0.25, 0.25, 0.28, 1)),
               ring_ob('pic_woofer_cone', (0.0, layout.WOOFER_Z), 102.5, 0.01, layout.BAFFLE_Y - 3.0, layout.BAFFLE_Y + 0.5,
                       (0.45, 0.45, 0.5, 1))]
steel, rubber = (0.35, 0.36, 0.40, 1), (0.08, 0.08, 0.08, 1)
plate_top, seat = layout.FLOOR_Z + layout.PLATE_T, layout.nut_seat_z()
hardware = []
for (xs, ys) in layout.STUDS:                     # M6 stud, rubber washer 20 x 3, steel washer (DIN 125) 12 x 1.6, nut 10 AF x 5
    hardware += [post_ob('pic_stud', xs, ys, layout.BOX_TOP_Z, seat + layout.NUT_STACK['nut'] + 3.0, 3.0, steel),
                 post_ob('pic_rubber', xs, ys, plate_top, plate_top + layout.NUT_STACK['rubber'], 10.0, rubber),
                 post_ob('pic_washer', xs, ys, plate_top + layout.NUT_STACK['rubber'], seat, 6.0, steel),
                 post_ob('pic_nut', xs, ys, seat, seat + layout.NUT_STACK['nut'], 10.0 / math.sqrt(3.0), steel, n=6)]
tail = bpy.data.objects.get('CH_Tail')
was = {o.name: o.hide_render for o in sc.objects if o not in scene_extra + hardware}   # the pictures before and after this one
tail_colour = tuple(tail.color) if tail is not None else None
feet_shown = list(pics.values()) + [o for o in (tail,) if o is not None] + scene_extra[:1] + hardware
for o in sc.objects:
    if o.type == 'MESH':
        o.hide_render = o not in feet_shown
if tail is not None:
    tail.color = (0.74, 0.76, 0.82, 1)
# the right-hand feet from the box's side, a little ahead and above: the front nut in its scoop, the rear nut, the cable boss
shoot('34_feet_from_the_side', (1, -0.35, 0.2), scale=330.0, res=(1000, 800), target=Vector((60.0, 45.0, layout.BOX_TOP_Z + 40.0)))
for o in sc.objects:
    o.hide_render = was.get(o.name, True)                # the box and the hardware stay hidden until the overview pictures
if tail is not None:
    tail.color = tail_colour
guard = bpy.data.objects.get('CH_Guard')        # driver protector (decision 45, 2026-12-10); its magnets are printed in (plan Task 5)
if guard is not None:
    z4 = rep['params']['Z4']
    guard.hide_render = False; guard.color = (0.95, 0.5, 0.1, 1.0)
    shoot('36_guard_front', (0, -1, 0), scale=470.0, target=Vector((0.0, -150.0, z4)))
    shoot('36_guard_three_quarter', (-0.8, -1, 0.45), scale=330.0, target=Vector((0.0, -140.0, z4)))
    show_head(False)
    shoot('36_guard_alone_from_behind', (0.5, 1, 0.5), scale=300.0, target=Vector((0.0, -145.0, z4)))
    guard.hide_render = True
    for ob in pics.values():
        ob.hide_render = False

# ---- the four overview pictures (plan Task 11): the head on its box, the woofer's frame on the baffle; since the head revision
# (Task 7) with the feet's hardware, from where the feet, the front feet's scoops and the cable bosses show
cguide = bpy.data.objects.get('CH_CableGuide')   # the top cable guide on the box top (2026-12-23)
if cguide is not None:
    cguide.color = (0.35, 0.36, 0.40, 1)


def tube_ob(name, a, b, r, colour):
    """a round rod from a to b: a cord's stand-in in the pictures (a flat 8 x 4 cord, drawn round)"""
    a, b = Vector(a), Vector(b)
    q = Vector((0.0, 0.0, 1.0)).rotation_difference((b - a).normalized())
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=(b - a).length,
                          matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4())
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.color = colour
    cord = bpy.data.materials.get('pic_cord') or bpy.data.materials.new('pic_cord')
    cord.diffuse_color = colour; me.materials.append(cord)
    return ob


cords = []                                        # each cord from its pipe's mouth to its channel's top, then down through the guide
for p in rep['cable']['pipe_list']:
    way = [p['route_from_xyz']] + p['route_via_xyz'] + [p['route_to_xyz']]
    cords += [tube_ob('pic_cord', a, b, 2.5, (0.12, 0.12, 0.13, 1)) for a, b in zip(way, way[1:])]
    b = way[-1]
    cords.append(tube_ob('pic_cord', b, (b[0], b[1], layout.BOX_TOP_Z - layout.MDF_T - layout.CABLE_GUIDE['proud'] - 15.0), 2.0,
                         (0.12, 0.12, 0.13, 1)))
shown = list(pics.values()) + [o for o in (tail, guard, cguide) if o is not None] + hardware + cords
for o in sc.objects:                              # the assembly only: no guide, plugs or test pieces
    if o.type == 'MESH':
        o.hide_render = o not in shown + scene_extra
if tail is not None:
    tail.color = (0.74, 0.76, 0.82, 1)
if guard is not None:
    guard.color = (0.95, 0.5, 0.1, 1.0)
box_ctr = Vector((0.0, 40.0, z4 - 130.0))
# from the right, a little above the axis: both right-hand feet on the plate, the front one's scoop, the right cable boss
shoot('closed_head_side', (1, 0, 0.12), scale=800.0, res=(1100, 1100), target=box_ctr)
# from the front, turned 35 degrees to the right and from above: Q's front, and behind it the plate and the right rear foot
shoot('closed_head_front', (0.7, -1, 0.45), scale=800.0, res=(1100, 1100), target=box_ctr)
halves = []                                       # the plane X = 0, seen from +X
for ob in shown + scene_extra:
    bm = bm_of(ob)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0.6, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    me = bpy.data.meshes.new('secx_' + ob.name); bm.to_mesh(me); bm.free()
    h = bpy.data.objects.new('secx_' + ob.name, me); sc.collection.objects.link(h); h.color = ob.color
    halves.append(h); ob.hide_render = True
shoot('closed_head_section', (1, 0, 0), scale=800.0, res=(1100, 1100), target=box_ctr)
for h in halves:
    bpy.data.objects.remove(h)
for ob in shown + scene_extra:
    ob.hide_render = False
# the cords' way in (owner, 2026-12-23): each flank's letter by its pipe, and the guide on the box top from behind, its W and T and
# its channels, the cords going in. Painted as the build painted them (the grooves dark), with cavity shading
sh.color_type = 'MATERIAL'; sh.show_cavity = True
shoot('37_cable_entry_left_W', (-1, 0.25, 0.3), scale=300.0, res=(1000, 800), target=Vector((-55.0, 120.0, layout.BOX_TOP_Z + 45.0)))
shoot('37_cable_entry_right_T', (1, 0.25, 0.3), scale=300.0, res=(1000, 800), target=Vector((55.0, 120.0, layout.BOX_TOP_Z + 45.0)))
cx, cy = layout.CABLE_HOLE
# the guide itself: its letters, its channels and the putty pocket, from above and a little behind, on the bare box top. The tail
# hangs 37.5 mm over it, so the head, its ring, the tail and the cords are hidden for this one (final review 2026-12-23, I1)
over = [o for o in shown if o is not cguide and not o.hide_render]
for o in over:
    o.hide_render = True
shoot('38_cable_guide_from_above', (0.0, 0.45, 1.0), scale=75.0, res=(1000, 800), target=Vector((cx, cy, layout.BOX_TOP_Z + 6.0)))
for o in over:
    o.hide_render = False
sh.color_type = 'OBJECT'; sh.show_cavity = False
moved = []                                        # exploded: tail 120 back, guide 150 down, ring and protector 120 forward
for name, off in (('CH_Tail', (0, 120, 0)), ('CH_DrillGuide', (0, 0, -150)), ('CH_Ring', (0, -120, 0)), ('CH_Guard', (0, -120, 0))):
    ob = bpy.data.objects.get(name)
    if ob is None:
        continue
    ob.hide_render = False
    if name == 'CH_DrillGuide':
        ob.color = (0.35, 0.6, 0.35, 1)
    if name == 'CH_Guard':
        ob.color = (0.95, 0.5, 0.1, 1.0)
    ob.location = Vector(off); moved.append(ob)
for ob in scene_extra + cords + [o for o in (cguide,) if o is not None]:    # the box is hidden here, so the cords and the cable guide
    ob.hide_render = True                                                    # on its top go with it (final review 2026-12-23, M6)
# from the left, ahead and above: the left-hand feet on the plate, the front one's scoop, the left cable boss, and the tail's spigot
shoot('closed_head_exploded', (-1, -0.6, 0.35), scale=850.0, res=(1200, 1200), target=Vector((0.0, 20.0, z4 - 60.0)))
for ob in moved:
    ob.location = Vector((0, 0, 0))
for ob in scene_extra + hardware + cords:
    bpy.data.objects.remove(ob)

rep['audit'] = audit
json.dump(rep, open(REP, 'w'), indent=1)
print('AUDIT parts', json.dumps(audit['parts']))
print('AUDIT problems (%d):' % len(audit['problems']))
for p in audit['problems'][:40]:
    print('   -', p)
print('SAVED_BLEND: False')
