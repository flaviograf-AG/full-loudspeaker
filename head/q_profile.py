"""q_profile.py - Q's meridian: the head's front as a function of azimuth, in one place (pure Python, no Blender).

The build, its audits and the simulation skin all read the front from here (spec 2026-12-24-q-head-design.md, section 2).
Ported from the 2026-12-24 rim study, flower_real.py (`polyline` in mode 'a110', `resample`, `round_corners`) and
rim_study.py (`R_CREST`, `RS`, `ZS`), which made the simulated skin; the changes are listed below.

Coordinates, mm: r is the distance from the driver's axis; Y runs back (the listener is at -Y); z is the height towards
the listener from the driver's flange front, so y = es.DRIVER_FRONT_Y - z. The study worked in z; this module returns y.
phi is the azimuth round the axis, measured from straight up (a tip) here; Q repeats every 90 degrees and mirrors about
every 45, so any convention gives the same shape and phi may be any angle.

Per azimuth, in order along the profile (s = arc length from START):
  1. START (58, 0) to (R_S, z_ring), then flat at z_ring out to the crest R_CREST (ring over the driver's screws and the
     ring round it: flat, not rising as today);
  2. a circular arc rolling back, centre (R_CREST, z_ring - rho), rho = nose(phi) - R_CREST, from 0 degrees (straight
     ahead) through the widest point (90 degrees, r = nose(phi)) to ARC_END_DEG (110);
  3. the corner between the arc and the 45-degree back is trimmed with a fillet of radius TURN_R tangent to both (the line
     is the 45-degree line through the arc's 110-degree end point, so the line and the crease do not move);
  4. the 45-degree line (1 mm in per mm back, the steepest a nose-up print takes without support) until it meets
     bubble.outer_r: the crease (meet_y);
  5. on along the bubble for 55 mm, so the rounding of the crease has something to work on;
  6. a Gaussian pass along the profile (sigma SIGMA, not within KEEP_FRONT of START nor within KEEP_BACK of the extended end,
     as in the study) rounds every corner, including the crease; then the back is CUT 4 sigma (16 mm) behind the crease
     along the profile, where the rounded curve lies back on the bubble. The study left the rounding running to the tail.
     A Gaussian shrinks any curved line by sigma^2 / (2 R): the bubble's own belly, R about 55 mm in the gaps, would leave the
     back's end 0.15 mm inside the bubble, so the pass also fades to nothing over the last FADE_BACK (8 mm) before the cut;
     the end then lies exactly on bubble.outer_r. The crease's own rounding has died away by 8 mm past it (0.07 mm).

Differences from the study: the 15 mm fillet is new (spec 2026-12-24, owner's backs); the profile is resampled finely
(0.25 mm) before the pass instead of in 300 steps; the kernel reaches int(4 sigma / h + 0.5) samples either side (scipy's
gaussian_filter1d rule; the study's int(4 sigma / h) is one sample shorter, 1.3e-4 mm off); meet_y is bisected, not stepped
at 0.5 mm (the spec's -35.6 and 89.3 are the stepped values).

numpy only (ruling R15, 2026-12-25): the build runs in Blender's bundled Python, which has numpy but no scipy. The pass is the
study's np.convolve with edge padding, and the crease a plain bisection; both agree with scipy's gaussian_filter1d (mode
'nearest') and brentq to 3e-11 mm.

Prior art checked: the 2026-12-24 study's own flower_real.py / rim_study.py (ported), scipy gaussian_filter1d and brentq (matched,
not imported: Blender has no scipy), CadQuery/build123d (rejected: the build is Blender, and a meridian function is all it needs).
"""
import functools
import math

import numpy as np

import bubble
import es_profile as es

NOSE_LO = 135.0                  # outline radius in the gaps (45, 135, 225, 315 degrees)
NOSE_HI = 180.0                  # outline radius at the tips (0, 90, 180, 270 degrees)
R_CREST = 90.0                   # the flat ends and the arc starts here: just outside the ring over the driver's screws
ARC_END_DEG = 110.0              # the arc stops here; the 45-degree back goes on from this point
TURN_R = 15.0                    # the fillet between the arc and the 45-degree back
BACK_DEG = 45.0                  # the back's angle to the axis: 1 mm in per mm back
SIGMA = 4.0                      # the Gaussian rounding, mm along the profile
KEEP_FRONT = 70.0                # no rounding within this arc length of START (the ring and the flat's start stay sharp)
KEEP_BACK = 15.0                 # no rounding within this length of the extended profile's end (study; 1 over the kept part)
FADE_BACK = 8.0                  # the rounding fades out over the last 8 mm (2 sigma) before the cut: see round_corners
START = (58.0, 0.0)              # (r, z): where the driver's front meets the ring's line, as in the study

_STEP = 0.25                     # mm: spacing of the resampled profile the pass runs on
_EXTEND = 55.0                   # mm along the profile on the bubble past the crease (>= 50: the pass's end weight is 1 there)
_CUT = 4.0 * SIGMA               # the back ends this far past the crease along the profile
_QUARTER = math.pi / 2


def nose(phi):
    """outline radius at azimuth phi (radians): NOSE_HI at the tips, NOSE_LO in the gaps. Float or ndarray."""
    v = NOSE_LO + (NOSE_HI - NOSE_LO) * (0.5 + 0.5 * np.cos(4.0 * np.asarray(phi, float)))
    return float(v) if np.ndim(phi) == 0 else v


def z_ring():
    """height of the flat front above the flange front: the cone's line at R_S, but at least 3.0 mm (the screw pocket's 1.8
    plus the 1.2 cover). Read from es_profile at each call."""
    return max(es.z_start(), es.POCKET['depth'] + es.COVER_MIN)


def ring_y():
    return es.DRIVER_FRONT_Y - z_ring()


def _reduce(phi):
    """phi folded to 0..45 degrees: the distance from the nearest tip (Q repeats every 90 and mirrors every 45)"""
    return abs((float(phi) + _QUARTER / 2) % _QUARTER - _QUARTER / 2)


def _key(phi):
    """the cache key of an azimuth: reduced to 0..45 degrees, rounded to 1e-9 rad"""
    return round(_reduce(phi), 9)


def _rb(y):
    return float(bubble.outer_r(y))


# ---- the pieces of one meridian, (r, z) ------------------------------------------------------------------------------------

def _arc_and_line(phi_red, zr):
    """geometry shared by profile and meet_y: the arc's centre and rho, the fillet's two tangent points and centre, the line"""
    rho = float(nose(phi_red)) - R_CREST
    c = np.array([R_CREST, zr - rho])
    t = math.radians(ARC_END_DEG)
    p = c + rho * np.array([math.sin(t), math.cos(t)])                       # the arc's 110-degree end point
    b = math.radians(BACK_DEG)
    d = np.array([-math.sin(b), -math.cos(b)])                               # the back's direction: in and back (r, z)
    n = np.array([d[1], -d[0]])                                              # to the right of the heading: the arc's centre side
    q0 = p + TURN_R * n - c                                                  # fillet centre F = q0 + c + s d, |F - c| = rho - TURN_R
    bq = q0 @ d
    disc = bq * bq - (q0 @ q0 - (rho - TURN_R) ** 2)
    roots = (-bq - math.sqrt(disc), -bq + math.sqrt(disc))
    s = min(roots, key=abs)                                                  # the root next to P: the fillet that trims this corner
    f = p + TURN_R * n + s * d
    t_line = p + s * d
    t_arc = c + rho * (f - c) / (rho - TURN_R)
    return dict(rho=rho, c=c, p=p, d=d, f=f, t_arc=t_arc, t_line=t_line)


def _bisect(f, a, b, xtol=1e-10):
    """a root of f between a and b (f(a) > 0 >= f(b)), halved until the bracket is under xtol"""
    while b - a > xtol:
        m = 0.5 * (a + b)
        if f(m) > 0:
            a = m
        else:
            b = m
    return 0.5 * (a + b)


def _meet_u(g):
    """distance u along the 45-degree line from the arc's end point P to the bubble: the crease. Bisected."""
    zr_dy = es.DRIVER_FRONT_Y

    def gap(u):
        r, z = g['p'] + u * g['d']
        return r - _rb(zr_dy - z)

    if gap(0.0) <= 0:
        raise ValueError('the arc reaches the bubble before its end: no 45-degree back')
    u = 0.0
    while True:
        u1 = u + 1.0
        if u1 > 400.0:
            raise ValueError('the 45-degree back never meets the bubble')
        if gap(u1) <= 0:
            return _bisect(gap, u, u1)
        u = u1


@functools.lru_cache(maxsize=4096)
def _meet(phi_red, zr):
    g = _arc_and_line(phi_red, zr)
    u = _meet_u(g)
    r, z = g['p'] + u * g['d']
    return es.DRIVER_FRONT_Y - z, r, g, u


def meet_y(phi):
    """Y where the unrounded 45-degree back first meets the bubble's outside (the crease), exact"""
    return _meet(_key(phi), z_ring())[0]


def _polyline(phi_red, zr):
    """the unrounded profile from START to 55 mm past the crease, as (r, z) rows, and the arc length of the crease"""
    y_m, r_m, g, u = _meet(phi_red, zr)
    pts = [START, (es.R_S, zr), (R_CREST, zr)]
    rho, c = g['rho'], g['c']
    a1 = math.atan2(g['t_arc'][0] - c[0], g['t_arc'][1] - c[1])              # arc angle at the fillet's first tangent point
    n = max(2, int(math.ceil(rho * a1 / 0.5)))
    pts += [tuple(c + rho * np.array([math.sin(t), math.cos(t)])) for t in np.linspace(0.0, a1, n + 1)[1:]]
    f = g['f']
    b0 = math.atan2(g['t_arc'][1] - f[1], g['t_arc'][0] - f[0])
    b1 = math.atan2(g['t_line'][1] - f[1], g['t_line'][0] - f[0])
    while b1 > b0:                                                           # the fillet turns the same way as the arc
        b1 -= 2 * math.pi
    n = max(2, int(math.ceil(TURN_R * (b0 - b1) / 0.25)))
    pts += [tuple(f + TURN_R * np.array([math.cos(t), math.sin(t)])) for t in np.linspace(b0, b1, n + 1)[1:]]
    pts.append((r_m, es.DRIVER_FRONT_Y - y_m))                               # the crease (the line is straight up to it)
    i_crease = len(pts) - 1
    y, run = y_m, 0.0
    while run < _EXTEND:                                                     # on along the bubble
        y += 0.5
        q = (_rb(y), es.DRIVER_FRONT_Y - y)
        run += math.hypot(q[0] - pts[-1][0], q[1] - pts[-1][1])
        pts.append(q)
    out, i_out = [pts[0]], 0
    for i, q in enumerate(pts[1:], 1):
        if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-9:
            out.append(q)
        if i == i_crease:
            i_out = len(out) - 1
    p = np.array(out)
    s_crease = np.hypot(*np.diff(p[:i_out + 1], axis=0).T).sum()
    return p, s_crease


def resample(p, n):
    """n points uniform in arc length along the polyline p"""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, d[-1], n)
    return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]


def round_corners(q, sigma_mm=SIGMA, keep_front_mm=KEEP_FRONT, keep_back_mm=KEEP_BACK, s_cut=None, fade_mm=FADE_BACK):
    """Gaussian pass along a uniformly spaced profile q (rows (r, z)); the weight is 0 within keep_front_mm of the start and
    ramps to 1 over 10 mm, and likewise at the end (study: round_corners). s_cut: the arc length where the profile will be
    cut; the pass fades to nothing over the fade_mm before it, so the cut lies on the unrounded profile."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    h = s[1] - s[0]
    k = np.arange(-int(4.0 * sigma_mm / h + 0.5), int(4.0 * sigma_mm / h + 0.5) + 1)   # 4 sigma either side
    g = np.exp(-0.5 * (k * h / sigma_mm) ** 2)
    g /= g.sum()
    pad = len(k) // 2
    sm = np.c_[[np.convolve(np.pad(q[:, i], pad, mode='edge'), g, mode='valid') for i in range(2)]].T
    w = np.clip((s - keep_front_mm) / 10.0, 0, 1) * np.clip((s[-1] - s - keep_back_mm) / 10.0, 0, 1)
    if s_cut is not None:
        w = w * np.clip((s_cut - s) / fade_mm, 0, 1)
    return q * (1 - w[:, None]) + sm * w[:, None]


@functools.lru_cache(maxsize=4096)
def _native(phi_red, zr):
    """the rounded front and back at full resolution, as (r, y) rows: front from R_SEAM to the widest point, back from there
    to the cut 16 mm past the crease. Arrays are read-only."""
    p, s_crease = _polyline(phi_red, zr)
    length = np.hypot(*np.diff(p, axis=0).T).sum()
    n = int(length / _STEP) + 1
    u = resample(p, n)                                       # uniform in arc length: s[i] = i * h on the unrounded profile
    s = np.linspace(0.0, length, n)
    s_cut = s_crease + _CUT
    q = round_corners(u, s_cut=s_cut)
    i_cut = int(np.searchsorted(s, s_cut, side='right')) - 1
    q = np.vstack([q[:i_cut + 1], [np.interp(s_cut, s, u[:, 0]), np.interp(s_cut, s, u[:, 1])]])   # the cut: unrounded, on the bubble
    s = np.r_[s[:i_cut + 1], s_cut]
    i_w = int(np.argmax(q[:, 0]))
    yq = np.c_[q[:, 0], es.DRIVER_FRONT_Y - q[:, 1]]
    s_seam = np.interp(es.R_SEAM, q[:i_w + 1, 0], s[:i_w + 1])
    i0 = int(np.searchsorted(s, s_seam))
    seam = np.array([es.R_SEAM, np.interp(s_seam, s, yq[:, 1])])
    front = np.vstack([seam, yq[i0:i_w + 1]])
    back = yq[i_w:]
    front.flags.writeable = back.flags.writeable = False
    return front, back


def profile(phi, n_front=64, n_back=52):
    """(front, back): ndarrays of (r, y) rows, rounded. front runs from R_SEAM out to the widest point; back from the widest
    point to 16 mm (along the profile) past where it meets the bubble, y increasing; its last point lies on bubble.outer_r."""
    front, back = _native(_key(phi), z_ring())
    return resample(front, n_front), resample(back, n_back)


def widest_r(phi):
    """the front's widest radius at azimuth phi (nose(phi), less the rounding's shrink of a few tenths of a mm)"""
    return float(_native(_key(phi), z_ring())[0][-1, 0])


# ---- front_y and back_y: exact per azimuth ----------------------------------------------------------------------------------

@functools.lru_cache(maxsize=4096)
def _curves(phi_red, zr):
    """the front as (r, y) rows, and the back's falling stretch (the widest point to its innermost point) with r ascending,
    for interpolation by r"""
    front, back = _native(phi_red, zr)
    i_in = int(np.argmin(back[:, 0]))
    return front, back[:i_in + 1][::-1]


def _eval(r, phi, which):
    """y at radius r on the exact curve of each distinct azimuth in phi (reduced to 0..45 degrees and rounded to 1e-9 rad), by
    np.interp on that curve's native 0.25 mm points. No interpolation between azimuths: a grid of azimuth nodes is
    wrong by millimetres near the widest point, where the curve is vertical and each node's widest r differs. The first call at a new azimuth builds its curve (about 20 ms); a 72-azimuth call costs about 1.5 s once."""
    r, phi = np.broadcast_arrays(np.asarray(r, float), np.asarray(phi, float))
    out = np.empty(r.shape)
    flat_r, flat_out = r.reshape(-1), out.reshape(-1)
    keys = np.array([_key(a) for a in phi.reshape(-1)])
    zr = z_ring()
    for k in np.unique(keys):
        sel = keys == k
        front, fall = _curves(float(k), zr)
        if which == 'front':
            y = np.interp(flat_r[sel], front[:, 0], front[:, 1])
            y = np.where(flat_r[sel] <= R_CREST, ring_y(), y)                # flat, exactly, to the crest
        else:
            y = np.interp(flat_r[sel], fall[:, 0], fall[:, 1])
        flat_out[sel] = y
    return out if out.ndim else float(out)


def front_y(r, phi):
    """Y of the front at radius r and azimuth phi: ring_y() out to R_CREST, then the roll-back; clamped to the widest point
    beyond it. Vectorised over r and phi (broadcast together). Agrees with profile(phi) to the profile's own sampling."""
    return _eval(r, phi, 'front')


def back_y(r, phi):
    """Y of the petal back at radius r and azimuth phi, on the stretch from the widest point inwards to the back's innermost
    point (where the back runs on along the bubble's rising front in the gaps, r grows again and is left out); clamped
    outside that stretch. Vectorised over r and phi (broadcast together)."""
    return _eval(r, phi, 'back')
