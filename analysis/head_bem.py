"""head_bem.py - how the coax's sound leaves the closed head, and the woofer's the box, by the boundary-element method.

The sibling project's waveguide_bem.py (TL v2, the owner's, MIT) adapted to the closed head and the SICA 5.5 C 1.5 CP:
its solver (bempp-cl, Burton-Miller, checked first against a pulsating sphere) and its method (each ring of the driver
moved alone, the rings fitted afterwards to SICA's measured beam by head_gain.py), on the head as it is built.

Run in the environment that has bempp-cl and gmsh (head/README.md, "Head simulation"), after the skins:
  "$B" -b closed_head.blend --python analysis/bem_skin.py      (from head/: writes analysis/head_bem/skins/)
  python analysis/head_bem.py                (all cases, an hour or two; first the sphere check)
  python analysis/head_bem.py head sica_a    (only these cases; the others stay as they are in the file)
  python analysis/head_bem.py head head_box head_box_mh      (the built Q head's check, spec 2026-12-24 section 9: about
                                                              70 min, measured 2026-12-25: head 39, head_box 7, head_box_mh 25)
Writes analysis/head_bem/head_bem.json; analysis/smoothness.py --check then scores the head on the box against the bar.

Cases:
  head        the coax in the head alone, 150 Hz - 8 kHz, four meshes (finer as the frequency rises; each checked
              against the next at one shared frequency);
  sica_a/b    the same driver flush in two likely 8 L test boxes of SICA's (SICA gives no front size);
  head_box    the head on the woofer box (its upper front corners cut), 60 Hz - 1.35 kHz: the coax low down, and the
              woofer as a flat piston on the baffle, set against the same piston in an endless wall (Rayleigh's integral,
              exact): the box's step;
  head_box_mh the coax in the head on the box, 450 Hz - 4.5 kHz (two meshes, M and H): what smoothness.py scores.
The two box cases are meshed as the 2026-12-24 study meshed its heads on the box (scratch rim_study/flower_box.py, ported):
the triangles graded by the distance from the coax, fine out to 250 mm, coarser over the rest of the box and the bubble,
coarser still over the box's far half (BOX_SIZES), so the box adds few unknowns and the check is meshed as its bar was.

Simplified: rigid walls; the rings move as stiff pieces (their real movement is fitted later); the driver protector and
pockets under 2.5 mm left out (bem_skin.py), and every skin smoothed lightly (SMOOTH; how far it moved is in the results).
Free field: no floor, no room.

Prior art checked: bempp-cl (open-source BEM library; TL v2's script, checked against a sphere to 0.03 dB) chosen;
ABEC/AKABAK (the usual waveguide tool) has no free scripting; BEMPPSolver, ElectroacPy and Boundary Lab wrap bempp-cl
for meshes they build themselves; flat-baffle tools (VituixCAD's diffraction tool, The Edge, Boxsim) cannot hold a 3D
head. The mesh: gmsh's own STL remeshing (its tutorial t13: classifySurfaces, createGeometry), as in TL v2.
"""
import json
import math
import os
import sys
import time

import gmsh
import numpy as np
import scipy.linalg
import trimesh
import bempp_cl.api as bempp

HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(HERE, 'head_bem', 'skins')
OUT = os.path.join(HERE, 'head_bem', 'head_bem.json')
FR = json.load(open(os.path.join(SK, 'frame.json')))
C, RHO = 343.0, 1.2
DIST = 3.0                                            # m, the listener's distance (as system.py)
SD_COAX, SD_WOOFER = 78.5e-4, 216e-4                  # m2: SICA 5.5 sheet; SB23CACS45-4 sheet
A_WOOFER = math.sqrt(SD_WOOFER / math.pi) * 1000      # mm, the woofer's piston radius (82.9)
# radii in mm: the dome, four rings of the cone, the surround (the tweeter's housing, r 12.5-18, stands still)
RINGS = ((0.0, 12.5), (18.0, 24.5), (24.5, 30.5), (30.5, 36.5), (36.5, 42.5), (42.5, 57.5))
R_MOVE = 57.5                                         # the surround's outer edge; it moves less and less towards it
FREQ = [150, 250, 350, 450, 550, 650, 750, 850, 950, 1050, 1200, 1350, 1500, 1650, 1800, 1950, 2100, 2250, 2400, 2600,
        2800, 3000, 3300, 3600, 4000, 4500, 5000, 5600, 6300, 7100, 8000]
FREQ_BOX = [60, 80, 100, 125] + [f for f in FREQ if f <= 1350]       # the head case's own frequencies, so the two combine
# up to this frequency: triangle size in mm in front (and on the driver's front) and behind; each band is checked against the
# next one at its first shared frequency (OVERLAP)
MESHES = ((1300, 26.0, 40.0, 5.0), (3100, 17.0, 32.0, 4.0), (5600, 10.0, 20.0, 3.5), (8000, 7.0, 15.0, 3.0))
OVERLAP = (1200, 3000, 5000)
# the box cases, per band: triangle size in mm near the coax (out to 250 mm from it), beyond 250 mm, beyond 500 mm, on the
# driver's front, on the woofer (the study's flower_box.SIZES); and the coax's frequencies on the box (q_bar.json's)
BOX_SIZES = {'W': (26.0, 40.0, 60.0, 5.0, 12.0), 'M': (17.0, 32.0, 50.0, 4.0, None), 'H': (10.0, 20.0, 40.0, 3.5, None)}
FREQ_MH = {'M': [450, 650, 850, 1050, 1350, 1650, 1950, 2400, 3000], 'H': [3600, 4500]}
# Taubin passes (lambda 0.5, mu -0.53) on every skin before gmsh: the voxel skin's slivers otherwise leave gmsh a few pinched
# edges (tried 2026-12-24: 3 and 6 passes still leave some, 10 close every mesh). The same passes on every case, so the driver's
# face is the same in the head and in SICA's boxes and what the smoothing does to it divides out of the head's gain
SMOOTH = 10
ANGLES = tuple(range(0, 91, 5))
DIRS = {'side': lambda a: (math.sin(a), 0.0, math.cos(a)), 'up': lambda a: (0.0, math.sin(a), math.cos(a)),
        'down': lambda a: (0.0, -math.sin(a), math.cos(a))}


def to_bem(v):
    """head coordinates (mm) -> BEM frame (mm): x across, y up from the coax's axis, z towards the listener from its flange front"""
    v = np.asarray(v, float)
    return np.stack((v[:, 0], v[:, 2] - FR['z4'], FR['driver_front_y'] - v[:, 1]), 1)


def smoothed(name):
    """the skin after SMOOTH Taubin passes, written next to it; how far its points moved (mm), all and on the driver's face"""
    s = trimesh.load(os.path.join(SK, name + '.stl')); v0 = s.vertices.copy()
    trimesh.smoothing.filter_taubin(s, lamb=0.5, nu=-0.53, iterations=SMOOTH)
    assert s.is_watertight, name
    d = np.linalg.norm(s.vertices - v0, axis=1)
    zl = FR['driver_front_y'] - v0[:, 1]; rax = np.hypot(v0[:, 0], v0[:, 2] - FR['z4'])
    drv = (rax < 62) & (zl > -35) & (zl < 15)
    s.export(os.path.join(SK, name + '_smooth.stl'))
    r = lambda x: round(float(x), 2)
    return dict(passes=SMOOTH, moved_mean_mm=r(d.mean()), moved_99pct_mm=r(np.percentile(d, 99)), moved_max_mm=r(d.max()),
                driver_face_max_mm=r(d[drv].max()))


ZL = '((%g) - y)' % FR['driver_front_y']                 # gmsh's MathEval, head coordinates (lower case): ahead of the driver front
RAX = 'sqrt(x^2 + (z - (%g))^2)' % FR['z4']                # from the coax's axis


def finer_on_drivers(h, h_driver, h_woofer=None):
    """what the size field takes off on the driver's front (to h_driver) and on the woofer's (to h_woofer), from h"""
    f = ' - (%g) * (0.5 - 0.5 * tanh((%s - 76) / 5)) * (0.5 + 0.5 * tanh((%s + 40) / 4))' % (h - h_driver, RAX, ZL)
    if h_woofer:
        rw = 'sqrt(x^2 + (z - (%g))^2)' % FR['woofer_z']
        f += ' - (%g) * (0.5 - 0.5 * tanh((%s - (%g)) / 6)) * (0.5 + 0.5 * tanh((%s + 10) / 3))' % (h - h_woofer, rw, A_WOOFER + 12, ZL)
    return f


def head_sizes(h_front, h_back, h_driver, h_woofer=None):
    """the head's size field: h_front in front of the driver's front (from 60 mm behind it), h_back behind"""
    return '(%g) + (%g) * (0.5 + 0.5 * tanh((%s + 60) / 25))' % (h_back, h_front - h_back, ZL) + finer_on_drivers(h_front, h_driver, h_woofer)


def box_sizes(h_near, h_mid, h_far, h_driver, h_woofer=None):
    """the box cases' size field (the study's flower_box.remesh): h_near out to 250 mm from the coax's centre on its front, h_mid
    beyond, h_far beyond 500 mm"""
    d = 'sqrt(x^2 + (y - (%g))^2 + (z - (%g))^2)' % (FR['driver_front_y'], FR['z4'])
    f = '(%g) + (%g) * (0.5 + 0.5 * tanh((%s - 250) / 40)) + (%g) * (0.5 + 0.5 * tanh((%s - 500) / 60))' % (h_near, h_mid - h_near, d, h_far - h_mid, d)
    return f + finer_on_drivers(h_near, h_driver, h_woofer)


def remesh(name, sizes):
    """the smoothed skin remeshed by gmsh (t13: classify, reparametrize, mesh) with sizes in mm from the field `sizes` (head_sizes
    or box_sizes); trimesh, metres, BEM frame"""
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0)
    gmsh.merge(os.path.join(SK, name + '_smooth.stl'))
    gmsh.model.mesh.classifySurfaces(40 * math.pi / 180, True, True, math.pi)
    gmsh.model.mesh.createGeometry()
    gmsh.model.geo.synchronize()
    fld = gmsh.model.mesh.field; fld.add('MathEval', 1); fld.setString(1, 'F', sizes); fld.setAsBackgroundMesh(1)
    for k, v in (('Mesh.MeshSizeExtendFromBoundary', 0), ('Mesh.MeshSizeFromPoints', 0), ('Mesh.MeshSizeFromCurvature', 0),
                 ('Mesh.Algorithm', 6)):
        gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(2)
    ids, xyz, _ = gmsh.model.mesh.getNodes()
    pos = {int(i): n for n, i in enumerate(ids)}
    tri = []
    for dim, tag in gmsh.model.getEntities(2):
        types, _, nodes = gmsh.model.mesh.getElements(dim, tag)
        for t, nd in zip(types, nodes):
            if t == 2:
                tri.append(np.array([pos[int(i)] for i in nd]).reshape(-1, 3))
    gmsh.finalize()
    m = trimesh.Trimesh(to_bem(np.array(xyz).reshape(-1, 3)) / 1000, np.concatenate(tri), process=True)
    m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices(); trimesh.repair.fix_normals(m)
    assert m.is_watertight and m.volume > 0, (name, m.is_watertight, m.volume)
    return m


def radiate(m, vn, freqs, where, label=''):
    """pressure at the points `where` (n, 3) for the normal velocities vn (one column per source); Burton-Miller, time factor
    exp(-i w t) (TL v2's waveguide_bem.radiate, unchanged)"""
    grid = bempp.Grid(m.vertices.T.copy(), m.faces.T.astype('uint32').copy()); p1 = bempp.function_space(grid, 'P', 1); d0 = bempp.function_space(grid, 'DP', 0)
    b = bempp.operators.boundary; I11, I01 = (np.asarray(b.sparse.identity(s, p1, p1).weak_form().to_dense()) for s in (p1, d0))
    out = []
    for fq in freqs:
        t = time.time(); k = 2 * math.pi * fq / C; al = 1j / k; H = b.helmholtz
        q = 1j * 2 * math.pi * fq * RHO * vn
        A = 0.5 * I11 - H.double_layer(p1, p1, p1, k).weak_form().to_dense() + al * H.hypersingular(p1, p1, p1, k).weak_form().to_dense()
        R = -np.asarray(H.single_layer(d0, p1, p1, k).weak_form().to_dense() + al * (0.5 * I01 + H.adjoint_double_layer(d0, p1, p1, k).weak_form().to_dense()))
        u = scipy.linalg.solve(np.asarray(A), R @ q); pot = bempp.operators.potential.helmholtz; D, V = pot.double_layer(p1, where.T, k), pot.single_layer(d0, where.T, k)
        p = np.array([(D * bempp.GridFunction(p1, coefficients=u[:, n]) - V * bempp.GridFunction(d0, coefficients=q[:, n]))[0] for n in range(q.shape[1])])
        out.append(p); print('%s %5.0f Hz  %d unknowns  %.0f s' % (label, fq, p1.global_dof_count, time.time() - t), flush=True)
    return np.array(out)                                             # frequency, source, point


def coax_velocities(m):
    """one source per ring, 1 m/s along the axis (the surround less and less towards its outer edge)"""
    c = m.triangles_center * 1000; r = np.hypot(c[:, 0], c[:, 1]); n = m.face_normals
    on = (c[:, 2] > -30) & (c[:, 2] < 0.6) & (r < R_MOVE) & (n[:, 2] > 0.05)
    v = np.where(on, np.clip((R_MOVE - r) / (R_MOVE - RINGS[-1][0]), 0, 1), 0.0) * n[:, 2]
    v = np.where(r < RINGS[-1][0], np.where(on, n[:, 2], 0.0), v)
    return np.stack([np.where((r >= a) & (r < b), v, 0.0) for a, b in RINGS], axis=1)


def woofer_velocity(m):
    """the woofer as a flat piston on the baffle, 1 m/s along the axis"""
    c = m.triangles_center * 1000; n = m.face_normals; zb = FR['driver_front_y'] - FR['baffle_y']
    rw = np.hypot(c[:, 0], c[:, 1] - (FR['woofer_z'] - FR['z4']))
    return np.where((np.abs(c[:, 2] - zb) < 1.5) & (n[:, 2] > 0.95) & (rw < A_WOOFER), n[:, 2], 0.0)


def rayleigh(m, v, freqs, where):
    """the same piston in an endless wall (Rayleigh's integral, exact for a flat piston), exp(-i w t)"""
    c, dS = m.triangles_center, m.area_faces * v
    R = np.linalg.norm(where[None, :, :] - c[:, None, :], axis=2)
    return np.array([(-1j * 2 * math.pi * f * RHO / (2 * math.pi)) * (dS[:, None] * np.exp(1j * 2 * math.pi * f / C * R) / R).sum(0) for f in freqs])


def points():
    return np.array([DIRS[d](math.radians(a)) for d in DIRS for a in ANGLES]) * DIST


def check_sphere():
    """TL v2's check: a pulsating sphere, also at its inner resonance, where the plain method fails"""
    m = trimesh.creation.icosphere(subdivisions=3, radius=0.1); a = 0.1; worst = 0
    for fq in (500.0, C / (2 * a)):
        k = 2 * math.pi * fq / C; R = 1.0
        ref = RHO * C * (-1j * k * a) / (1 - 1j * k * a) * a / R * np.exp(1j * k * (R - a))
        got = radiate(m, np.ones((len(m.faces), 1)), [fq], np.array([[0, 0, R]]), 'sphere')[0][0][0]
        print('sphere %.0f Hz: computed / exact = %.4f, phase %.2f deg' % (fq, abs(got / ref), math.degrees(np.angle(got / ref))), flush=True)
        worst = max(worst, abs(20 * math.log10(abs(got / ref))))
    assert worst < 0.5, worst
    return round(worst, 3)


def norm(p, freqs, sd):
    """pressure x distance, the travel time to the listener taken out, relative to sd moving at 1 m/s as a small source in an
    endless wall (1 = that); exp(-i w t), so a later sound has a larger angle"""
    f = np.asarray(freqs, float)
    return p * DIST * np.exp(-2j * math.pi * f * DIST / C)[:, None, None] / (-1j * f * RHO * sd)[:, None, None]


def run_coax(name):
    sm = smoothed(name); print(name, 'smoothing', sm, flush=True)
    pts = points(); parts, lo, meshes, checks = [], 0, [], {}
    for (hi, hf, hb, hd), ov in zip(MESHES, (None,) + OVERLAP):
        m = remesh(name, head_sizes(hf, hb, hd)); vn = coax_velocities(m)
        moved = (vn * m.area_faces[:, None]).sum(0) * 1e4
        meshes.append(dict(up_to_hz=hi, front_mm=hf, back_mm=hb, driver_mm=hd, triangles=len(m.faces), area_m2=round(float(m.area), 4),
                           moving_cm2=np.round(moved, 2).tolist()))
        print(name, meshes[-1], flush=True)
        fs = ([ov] if ov else []) + [f for f in FREQ if lo < f <= hi]
        p = radiate(m, vn, fs, pts, '%s %.0f mm' % (name, hf))
        if ov:
            prev = parts[-1]; j = list(prev[0]).index(ov)
            d = 20 * np.log10(np.abs(p[0].sum(0)[:len(ANGLES)] / prev[1][j].sum(0)[:len(ANGLES)]))
            checks['%d Hz, %g mm against %g mm, whole cone, side, dB' % (ov, hf, meshes[-2]['front_mm'])] = np.round(d, 2).tolist()
            print(name, 'mesh check at', ov, 'Hz, dB (side, 0-90 deg):', np.round(d, 2).tolist(), flush=True)
            p, fs = p[1:], fs[1:]
        parts.append((fs, p)); lo = hi
    fs = [f for part in parts for f in part[0]]; p = np.concatenate([part[1] for part in parts])
    return dict(freq_hz=fs, smoothing=sm, meshes=meshes, mesh_checks=checks, p=norm(p, fs, SD_COAX))


def box_mesh(band):
    """the head_box skin (smoothed) meshed for one band of BOX_SIZES; the mesh and its description"""
    m = remesh('head_box', box_sizes(*BOX_SIZES[band]))
    vn = coax_velocities(m)
    if band == 'W':
        vn = np.column_stack((vn, woofer_velocity(m)))
    moved = (vn * m.area_faces[:, None]).sum(0) * 1e4
    info = dict(band=band, sizes_mm=list(BOX_SIZES[band]), triangles=len(m.faces), area_m2=round(float(m.area), 4),
                volume_l=round(float(m.volume) * 1000, 1), moving_cm2=np.round(moved, 2).tolist())
    print('head_box', info, flush=True)
    return m, vn, info


def run_box():
    name, pts = 'head_box', points()
    sm = smoothed(name); print(name, 'smoothing', sm, flush=True)
    m, vn, mesh = box_mesh('W')
    p = radiate(m, vn, FREQ_BOX, pts, name)
    ref = rayleigh(m, vn[:, -1], FREQ_BOX, pts)
    wall = norm(ref[:, None, :], FREQ_BOX, SD_WOOFER)[:, 0, :]
    return dict(freq_hz=FREQ_BOX, smoothing=sm, meshes=[mesh], p=np.concatenate((norm(p[:, :-1], FREQ_BOX, SD_COAX), norm(p[:, -1:], FREQ_BOX, SD_WOOFER)), 1),
                woofer_in_wall=wall)


def run_box_mh():
    """the coax in the head on the box, FREQ_MH on the M and H meshes (the study's bands; q_bar.json's frequencies)"""
    sm = smoothed('head_box'); print('head_box_mh smoothing', sm, flush=True)
    meshes, fs, ps = [], [], []
    for band in ('M', 'H'):
        m, vn, info = box_mesh(band)
        meshes.append(info); fs += FREQ_MH[band]
        ps.append(radiate(m, vn, FREQ_MH[band], points(), 'head_box_mh %s' % band))
    return dict(freq_hz=fs, smoothing=sm, meshes=meshes, p=norm(np.concatenate(ps), fs, SD_COAX))


def save(name, res, sphere):
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}
    cpx = lambda z: dict(re=np.round(z.real, 5).tolist(), im=np.round(z.imag, 5).tolist())
    case = {k: (cpx(v) if isinstance(v, np.ndarray) and np.iscomplexobj(v) else v) for k, v in res.items()}
    head = dict(note=('result[case].p.re/im[frequency][source][point]: sound pressure x distance at DIST for 1 m/s of one source, '
                      'relative to its area (sd: SICA 5.5 78.5 cm2; the woofer 216 cm2) moving at 1 m/s as a small source in an endless wall, '
                      'the travel time to the listener taken out; time factor exp(-i w t), so a later sound has a larger angle. Sources: the '
                      'rings (ring_radii_mm), then in head_box the woofer. Points: for each direction in dirs, the angles from the axis'),
                dist_m=DIST, angles_deg=list(ANGLES), dirs=list(DIRS), ring_radii_mm=[list(r) for r in RINGS], sphere_check_worst_db=sphere,
                skins_frame=FR)
    same = all(json.loads(json.dumps(head[k])) == old.get(k) for k in ('angles_deg', 'dirs', 'ring_radii_mm', 'dist_m'))
    json.dump(dict(head, result=dict(old.get('result', {}) if same else {}, **{name: case})), open(OUT, 'w'))
    print('written', name, os.path.relpath(OUT, HERE), flush=True)


if __name__ == '__main__':
    sphere = check_sphere()
    if 'check' in sys.argv:
        sys.exit()
    want = [a for a in sys.argv[1:]] or ['head', 'sica_a', 'sica_b', 'head_box', 'head_box_mh']
    run = dict(head_box=run_box, head_box_mh=run_box_mh)
    for name in want:
        t0 = time.time()
        save(name, run[name]() if name in run else run_coax(name), sphere)
        print('%s done in %.0f min' % (name, (time.time() - t0) / 60), flush=True)
