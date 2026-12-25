"""Every hollow buried in a printed part must face its own air, in the print files themselves.

Final review, 2026-12-19 (Critical): bmesh's recalc_face_normals turns every closed shell outward on its own, so the
lowest magnet pocket (a hollow closed by a 0.5 mm film) was written to CH_Head.stl as an outward-facing lump.
Slicers in their default modes merge such a shell into the solid and print the pocket full. A shell that lies inside
another shell (odd ray parity) must have a negative signed volume; every other shell a positive one.
"""
import glob
import os
import struct

import numpy as np
import pytest
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # head/
ROOT = os.path.dirname(HERE)
STLS = sorted(glob.glob(os.path.join(HERE, 'print', '*.stl')) + glob.glob(os.path.join(ROOT, 'box', 'print', '*.stl')))
DIRS = np.array([[0.5773, 0.5774, 0.5775], [-0.2673, 0.5345, 0.8018], [0.8729, -0.2182, 0.4364]])


def load_stl(path):
    """binary STL -> triangles (n, 3, 3) in float64"""
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[80:84])[0]
    a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    return a['v'].astype(np.float64)


def shells(T):
    """the triangles' connected pieces (sharing a welded vertex), as index arrays"""
    _, inv = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True)
    F = inv.reshape(-1, 3)
    nv = F.max() + 1
    r = np.concatenate([F[:, 0], F[:, 1], F[:, 2]])
    c = np.concatenate([F[:, 1], F[:, 2], F[:, 0]])
    _, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(nv, nv)), directed=False)
    tl = lab[F[:, 0]]
    return [np.flatnonzero(tl == k) for k in np.unique(tl)]


def signed_volume(T):
    return float(np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6.0)


def crossings(p, d, T):
    """how many triangles of T the ray p + t d (t > 0) passes through (Moller-Trumbore)"""
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2)
    a = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1.0 / np.where(ok, a, 1.0), 0.0)
    s = p - T[:, 0]
    u = f * np.einsum('ij,ij->i', s, h)
    q = np.cross(s, e1)
    v = f * (q @ d)
    t = f * np.einsum('ij,ij->i', e2, q)
    return int(np.count_nonzero(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)))


def nested(T, idx, k):
    """is shell k inside another shell? the ray parity against the other shells, by a vote of three directions"""
    others = T[np.concatenate([i for j, i in enumerate(idx) if j != k])]
    p = T[idx[k][0]].mean(axis=0)
    votes = sum(crossings(p, d, others) % 2 for d in DIRS)
    return votes >= 2


@pytest.mark.parametrize('path', STLS, ids=[os.path.basename(p) for p in STLS])
def test_hollows_face_their_air(path):
    T = load_stl(path)
    idx = shells(T)
    wrong = []
    for k, i in enumerate(idx):
        vol = signed_volume(T[i])
        inside = len(idx) > 1 and nested(T, idx, k)
        if (inside and vol >= 0) or (not inside and vol <= 0):
            lo, hi = T[i].reshape(-1, 3).min(0), T[i].reshape(-1, 3).max(0)
            wrong.append('shell %d (%d triangles, %s..%s): %s, signed volume %+.2f cm3'
                         % (k, len(i), np.round(lo, 1).tolist(), np.round(hi, 1).tolist(),
                            'inside another' if inside else 'outer', vol / 1000.0))
    assert not wrong, '; '.join(wrong)


def test_head_plastic_volume_is_the_print_files(report):
    """the build's plastic volume counts the hollows as air: it equals the print file's signed volume. The print file holds the
    head with the ribs' snap-off support inside it (2026-12-23), so it is the print object's volume.
    Within 0.2 cm3 (Q head, 2026-12-25; 0.05 with the flower): the report's volume is bmesh's own tessellation of the mesh's quads
    and n-gons, the file holds the exporter's 'beauty' triangles, and on Q's curved front 25,748 faces lie up to 0.024 mm off
    their plane. Measured: 5190.205 cm3 as built, which the report rounds to 5190.21, and 5190.268 in the file; the test compares
    the report's 5190.21 with the file's 5190.268, 0.058 apart. A hollow facing the wrong way moves it by
    twice its volume: 4.16 cm3 for a magnet pocket (2.08), the head's smallest hollow"""
    T = load_stl(os.path.join(HERE, 'print', 'CH_Head.stl'))
    assert abs(signed_volume(T) / 1000.0 - report['rib_support']['print_object']['plastic_cm3']) < 0.2


def test_tail_stands_on_its_spigot(report):
    """head revision, Task 7: CH_Tail.stl stands tip up on its spigot's front end (model Y = spigot y0 + z'), so what touches the bed
    is the spigot's end ring out to its outside, with the feet of the six insert bosses inside it (they start on the same plane),
    and the file is as tall as the tail from that end to its tip"""
    T = load_stl(os.path.join(HERE, 'print', 'CH_Tail.stl'))
    t = report['tail']
    z = T[:, :, 2]
    assert z.min() == pytest.approx(0.0, abs=1e-3)
    assert z.max() == pytest.approx(t['tip_y'] - t['spigot']['y0'], abs=0.05)
    on_bed = T[(z < 1e-3).all(axis=1)].reshape(-1, 3)
    r = np.hypot(on_bed[:, 0], on_bed[:, 1])
    boss_in = min(rr for yy, rr in report['seam']['built']['screws'][0]['boss_yr'] if abs(yy - t['spigot']['y0']) < 1e-6)
    assert len(on_bed) > 0 and r.min() >= boss_in - 0.05
    assert r.max() == pytest.approx(t['spigot']['r_out'], abs=0.05)
