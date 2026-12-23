"""system.py - the whole speaker on paper: woofer box, the coax in the closed head, a passive crossover; on axis,
off axis and into the amplifier.

Sources, all carried over (nothing re-measured):
- woofer: bass_pr.py (T/S model, the radiator pair chosen in bass_options.py), on a box front WIDTH wide: the
  textbook baffle step (one pole, f = 115 / width; Linkwitz, Olson), half space -> full space below it. ESTIMATE:
  a BEM of box and head would replace it (the TL v2 pipeline, waveguide_bem.py, needs bempp-cl installed).
- coax mid and tweeter (SICA 5.5 C 1.5 CP, Z002810, since 2026-12-19): SICA's published curves (sica_trace.py:
  sica_z002810/*.frd, *.zma, minimum phase), the mid moved from SICA's 8 L vented test box into the closed bubble
  by the ratio of the two T/S models, and what the printed head adds at 0-60 degrees (TL v2 BEM, waveguide/gain.json,
  run with the 6.5's cone; the mid's spread moved to the 5.5's cone by cone_spread: an ESTIMATE).
- crossover parts: xover.py. Iron-core coils for the woofer (DCR 0.06 ohm/mH, e.g. Jantzen P-Core), air-core
  1.0-1.2 mm for the coax (0.35 ohm/mH): Claude's calls, stated in the note.

The crossover is found as VituixCAD's optimiser would: each branch fitted to an acoustic Linkwitz-Riley target
(4th order) at the two crossover points, listening window 0-30 degrees, then the sum checked. scipy least_squares.
"""
import json, math, os, sys
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bass_pr as bp
import xover as xo
from xover import series, shunt, L, C, R, ser

TL = xo.TL
F = np.logspace(math.log10(20), math.log10(20000), 500)
W = 2 * np.pi * F
S = 1j * W
C0 = 343.2
ANGLES = ('0', '10', '20', '30', '40', '50', '60')
WINDOW = ('0', '10', '20', '30')
WIDTH_M = 0.26
SPACING_M = 0.287          # woofer centre below the coax centre
# the woofer's acoustic centre behind the coax's: from the head's layout (head/layout.py acoustic_offset_mm), read there so the
# two cannot drift apart. 2.82 mm with the SICA 5.5 at its 23-degree cone (2026-12-19); the 6.5 head gave 4.7.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'head'))
import layout as _layout                                       # noqa: E402
WOOFER_BEHIND_M = _layout.acoustic_offset_mm() / 1000.0
LISTEN_M = 3.0
K_IRON, K_AIR = 0.06, 0.35  # coil resistance per mH

# ---------- woofer
# Two SB20PFCR-00, added mass per woofer from bass_options.best_tuning (flattest deepest tuning, cached)
PR_MODEL = 'SB20PFCR-00'
_PR = {}


def pr_choice(drv):
    if drv['name'] not in _PR:
        import bass_options as bo
        pr = [p for p in bo.radiators() if p['model'] == PR_MODEL][0]
        added, _ = bo.best_tuning(pr, drv)
        _PR[drv['name']] = dict(sd_cm2=pr['sd_cm2'], mms_g=pr['mms0_g'] + added, cms_mm_per_n=pr['cms_mm_per_n'], qms=pr['qms'])
    return _PR[drv['name']]


def baffle_step(width_m=WIDTH_M):
    w0 = 2 * np.pi * 115.0 / width_m
    return (S / w0 + 0.5) / (S / w0 + 1)


def woofer(drv=bp.WOOFER, pr=None, n_pr=2, vb_l=50.0, width_m=WIDTH_M):
    pr = pr or pr_choice(drv)
    r = bp.simulate(drv, vb_l, pr, n_pr, F, ql=10.0, volts=2.83)
    # calibrated to the data sheet's measured level (the T/S model reads 1.2-1.3 dB high, bass_pr tests)
    cal = drv['sens_2v83_db'] - float(bp.simulate(drv, vb_l, None, 0, np.array([400.0]), ql=math.inf)['spl_half_db'][0])
    half = bp.RHO * S * r['U'] / (2 * np.pi) * 10 ** (cal / 20)
    p = half * baffle_step(width_m)
    # the box's own bass roll-off: 1 from 400 Hz up (the voice coil's treble roll-off is not part of it)
    nat = np.where(F < 400, np.minimum(np.abs(half) / np.abs(half[np.argmin(abs(F - 400))]), 1.0), 1.0)
    extra = math.hypot(LISTEN_M, SPACING_M) - LISTEN_M + WOOFER_BEHIND_M
    return dict(p=p * np.exp(-1j * W * extra / C0), z=r['Z'], xd_per_v=r['xd_mm'] / 2.83, sim=r, nat=nat)


# ---------- the coax. The owner chose the SICA 5.5 C 1.5 CP (Z002810) on 2026-12-19, for its flatter mid near the
# tweeter crossover and its wider spread there; the 6.5 C 1.5 CP (Z004102) stays for comparison. T/S from each data
# sheet (driver pages dated 14/12/23; Z004102 as TL v2 tl_model.DRV); SICA's vented test box from page 1 of each.
COAXES = {
    'Z004102': dict(name='SICA 6.5 C 1.5 CP', Re=5.1, Le=0.44e-3, Bl=7.21, Mms=13.1e-3, Cms=745e-6, Qms=6.09, Sd=122.7e-4,
                    fs=50.8, test_box_l=18.0, test_fb_hz=55.0),
    'Z002810': dict(name='SICA 5.5 C 1.5 CP', Re=5.1, Le=0.50e-3, Bl=7.89, Mms=10.6e-3, Cms=621e-6, Qms=4.67, Sd=78.5e-4,
                    fs=62.0, test_box_l=8.0, test_fb_hz=68.0),
}
for _c in COAXES.values():
    _c['Rms'] = 2 * np.pi * _c['fs'] * _c['Mms'] / _c['Qms']
COAX = 'Z002810'
# The bubble's net air: the closed head as built round the 5.5 at 23 deg (head/closed_head_report.json, net_l: 14.14 L on
# 2026-12-19; the 6.5 head had 14.44), read from the build's report so the two cannot drift apart
BUBBLE_L = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'head',
                                       'closed_head_report.json'), encoding='utf-8'))['bubble']['net_l']
GAIN = json.load(open(os.path.join(TL, 'analysis', 'waveguide', 'gain.json')))


def head_gain(src, ang):
    g = np.log10(F)
    x = np.log10([40.0] + GAIN[src]['freq_hz'])
    mag = np.interp(g, x, [0.0] + GAIN[src]['gain_db'][ang])
    ph = np.interp(g, x, [0.0] + GAIN[src]['later_deg'][ang])
    return 10 ** (mag / 20) * np.exp(-1j * np.radians(ph))


def piston(code, ang):
    """|2 J1(x) / x|, x = k a sin(angle): a flat piston of the coax cone's effective radius (from Sd) in a wall"""
    from scipy.special import j1
    a = math.sqrt(COAXES[code]['Sd'] / math.pi)
    x = np.maximum(W / C0 * a * math.sin(math.radians(float(ang))), 1e-9)
    return np.abs(2 * j1(x) / x)


def cone_spread(code, ang):
    """TL v2's BEM moved the 6.5's cone (seven rings) in the head. For another coax its mid's spread is moved by the
    ratio of two flat pistons of the two cones' radii, each floored at -20 dB so that the 6.5's first null (4 kHz at
    60 degrees) cannot blow the ratio up. ESTIMATE: a BEM run of the reworked head (waveguide_bem.py) would replace it."""
    if code == 'Z004102':
        return np.ones_like(F)
    return np.maximum(piston(code, ang), 0.1) / np.maximum(piston('Z004102', ang), 0.1)


_COIL = {}


def coil(code):
    """Re + K (jw/6283)^n fitted to SICA's traced free-air impedance, 150 Hz - 6 kHz (as TL v2 does)."""
    if code not in _COIL:
        c = COAXES[code]
        zt = np.abs(xo.on_grid(F, xo.sica_file(code, 'woofer', 'zma'), 'zma'))
        m = (F > 150) & (F < 6000)
        s = S[m]
        mot = c['Bl'] ** 2 / (s * c['Mms'] + c['Rms'] + 1 / (s * c['Cms']))
        _COIL[code] = least_squares(lambda p: np.log(np.abs(c['Re'] + p[0] * (s / 6283) ** p[1] + mot) / zt[m]), [3.0, 0.6]).x
    return _COIL[code]


def _sica_cone(code, zbox):
    c = COAXES[code]
    k, n = coil(code)
    ze = c['Re'] + k * (S / 6283) ** n
    zm = S * c['Mms'] + c['Rms'] + 1 / (S * c['Cms']) + c['Sd'] ** 2 * zbox
    u = 2.83 * c['Bl'] / ze / (zm + c['Bl'] ** 2 / ze)
    return u, ze + c['Bl'] ** 2 / zm


def mid(code=None):
    """the coax's mid in the bubble: SICA's traced curve moved from SICA's vented test box into the closed bubble by
    the ratio of the two T/S models, then the head (TL v2 BEM) and the cone's spread. u: cone velocity in the bubble."""
    code = code or COAX
    c = COAXES[code]
    rho = bp.RHO
    cab_s = c['test_box_l'] * 1e-3 / (rho * C0 ** 2)
    map_s = 1 / ((2 * np.pi * c['test_fb_hz']) ** 2 * cab_s)
    zb_s = 1 / (S * cab_s + 1 / (S * map_s) + 2 * np.pi * c['test_fb_hz'] * cab_s / 7)
    u_s, _ = _sica_cone(code, zb_s)
    out_s = u_s * c['Sd'] * (1 - zb_s / (S * map_s))             # cone + port, SICA's box
    cab_b = BUBBLE_L * 1e-3 / (rho * C0 ** 2)
    zb_b = 1 / (S * cab_b)
    u_b, z_b = _sica_cone(code, zb_b)
    out_b = u_b * c['Sd']
    pub = xo.on_grid(F, xo.sica_file(code, 'woofer', 'frd'), 'frd')
    base = pub * out_b / out_s
    return dict(p={a: base * head_gain('woofer', a) * cone_spread(code, a) for a in ANGLES}, z=z_b, u=u_b)


def tweeter(code=None):
    code = code or COAX
    pub = xo.on_grid(F, xo.sica_file(code, 'tweeter', 'frd'), 'frd')
    pub = np.where(F < 700, pub * (F / 700) ** 4, pub)                 # below the trace: falls off (it is filtered anyway)
    z = xo.on_grid(F, xo.sica_file(code, 'tweeter', 'zma'), 'zma')
    return dict(p={a: pub * head_gain('tweeter', a) for a in ANGLES}, z=z)


# ---------- targets and networks
def lr4(fc, kind):
    s = S / (2 * np.pi * fc)
    b2 = 1 / (s * s + math.sqrt(2) * s + 1)
    return b2 * b2 if kind == 'lp' else (s * s * b2) ** 2


def pw_mean(ps):
    return np.sqrt(np.mean([np.abs(p) ** 2 for p in ps], axis=0))


def networks_a(x):
    """Option A, the simple one. x: woofer L1 mH, C1 uF; mid series C2 uF, shunt L2 mH, series L3 mH, shunt C3 uF +
    R3, series Rm; tweeter series Rt, C4 uF, shunt L4 mH, C5 uF."""
    l1, c1, c2, l2, l3, c3, r3, rm, rt, c4, l4, c5 = x
    w = [series(L(l1 * 1e-3, K_IRON * l1)), shunt(C(c1 * 1e-6))]
    m = [series(R(rm)), series(C(c2 * 1e-6)), shunt(L(l2 * 1e-3, K_AIR * l2)), series(L(l3 * 1e-3, K_AIR * l3)),
         shunt(ser(C(c3 * 1e-6), R(r3)))]
    t = [series(R(rt)), series(C(c4 * 1e-6)), shunt(L(l4 * 1e-3, K_AIR * l4)), series(C(c5 * 1e-6))]
    return w, m, t


def networks_b(x):
    """Option B: as A, but the woofer's low-pass is 3rd order (L - C - L). x[12] = L1b mH (second coil)."""
    w, m, t = networks_a(x[:12])
    w = [w[0], w[1], series(L(x[12] * 1e-3, K_IRON * x[12]))]
    return w, m, t


# Start: textbook LR2 at 220 Hz for a 4 ohm woofer (L = 2R/w, C = 1/(2Rw)), SICA's values in the coax network
X0 = [5.5, 100.0, 100.0, 6.0, 1.6, 4.7, 3.3, 1.0, 4.0, 2.2, 0.36, 4.7]
LO = [1.0, 20, 20, 0.5, 0.2, 0.5, 0.5, 0.01, 0.01, 0.5, 0.05, 0.5]
HI = [8.0, 330, 330, 12, 3, 20, 10, 10, 10, 15, 1.5, 20]
X0_B, LO_B, HI_B = X0 + [1.0], LO + [0.1], HI + [8.0]
Z_MIN = 3.2               # ohm, 80 % of 4 (IEC 60268-5): dips below it are penalised. Not reachable here: at 80-100 Hz
                          # the woofer (Re 3.3 ohm) sits in parallel with the mid's filter; the fit lifts the dip to ~2.7


def transfers(x, drv, net=None, rs=0.1):
    """Voltage transfer of each branch (with the amplifier's source resistance) and the load on the amplifier.
    They do not depend on the listening angle, so they are computed once."""
    w, m, t = (net or networks_a)(x)
    one = np.ones_like(F, dtype=complex)
    r = xo.system([dict(net=w, zload=drv['w']['z'], p=one), dict(net=m, zload=drv['m']['z'], p=one),
                   dict(net=t, zload=drv['t']['z'], p=one)], F, rs=rs)
    return r['each'], r['zin']


def run(x, drv, net=None, pol=(1, 1, 1), angles=ANGLES, rs=0.1):
    """Pressure at each angle: each = the branch's transfer x the bare driver x its polarity (+1 / -1)."""
    h, zin = transfers(x, drv, net, rs)
    out = {}
    for a in angles:
        each = [pol[0] * h[0] * drv['w']['p'], pol[1] * h[1] * drv['m']['p'][a], pol[2] * h[2] * drv['t']['p'][a]]
        out[a] = dict(p=sum(each), each=each, zin=zin)
    return out


def default_level(drv):
    """The woofer's full-space level (box front's baffle step done, its own bass roll-off taken out), 60-120 Hz,
    less a typical low-pass coil's loss."""
    m = (F > 60) & (F < 120)
    return float(np.mean(xo.db(drv['w']['p'][m] / drv['w']['nat'][m]))) - 0.7


def fit(drv, f_lo=220.0, f_hi=3000.0, level=None, net=None, x0=None, lo=None, hi=None, pols=None, free_level=True):
    """All parts at once, as VituixCAD's optimiser: the listening-window sum (0-30 deg, power average) flat at
    `level` over the box's own bass roll-off, 40 Hz - 16 kHz. No branch may exceed a 12 dB/oct Linkwitz-Riley
    slope (24 dB/oct for the tweeter) by more than 6 dB away from its band, and the load may not dip below Z_MIN.
    Both crossover points are pinned (see pins). Every polarity pairing of mid and tweeter is tried; the best
    one is returned."""
    net = net or networks_a
    x0, lo, hi = x0 or X0, lo or LO, hi or HI
    level = default_level(drv) if level is None else level
    nat = drv['w']['nat']
    # the system's loudness is fitted too (free_level, within 4 dB of the woofer's own level): the owner does not
    # need sensitivity, and a fixed level forces the woofer's coil to shape the bass it cannot shape
    lr2 = lambda fc, kind: ((1 / (1 + S / (2 * np.pi * fc))) ** 2 if kind == 'lp'
                            else ((S / (2 * np.pi * fc)) / (1 + S / (2 * np.pi * fc))) ** 2)
    shapes = [lr2(f_lo, 'lp') * nat, lr2(f_lo, 'hp') * lr2(f_hi, 'lp'), lr4(f_hi, 'hp')]
    away = [F > 4 * f_lo, (F < f_lo / 4) | (F > 4 * f_hi), F < f_hi / 4]
    ms = (F > 40) & (F < 16000)
    # the crossover points are the owner's (220 Hz) and SICA's minimum for its tweeter (3 kHz): at each, both
    # branches are 6 dB below the target level (Linkwitz-Riley), within a sixth of an octave either side
    pins = [(k, (F > fc * 2 ** (-1 / 6)) & (F < fc * 2 ** (1 / 6))) for k, fc in ((0, f_lo), (1, f_lo), (1, f_hi), (2, f_hi))]
    llo, lhi = np.log(lo), np.log(hi)
    best = None
    for pol in (pols or [(1, 1, 1), (1, -1, 1), (1, 1, -1), (1, -1, -1)]):
        def res(v, pol=pol):
            lx, dl = v[:-1], v[-1]
            p_t = 20e-6 * 10 ** ((level + dl) / 20)
            limits = [p_t * sh for sh in shapes]
            r = run(np.exp(lx), drv, net, pol, angles=WINDOW)
            out = [20 * np.log10(pw_mean([r[a]['p'] for a in WINDOW]) / p_t / nat)[ms]]
            for k in range(3):
                got = pw_mean([r[a]['each'][k] for a in WINDOW])
                out.append(np.clip(20 * np.log10(got / np.abs(limits[k])) - 6, 0, 40)[away[k]] * 0.5)
            for k, band in pins:
                got = pw_mean([r[a]['each'][k] for a in WINDOW])
                out.append((20 * np.log10(got / p_t / nat) + 6)[band] * 2)
            out.append(np.clip(Z_MIN - np.abs(r['0']['zin']), 0, None) * 3)
            return np.concatenate(out)
        dmax = 4.0 if free_level else 1e-6
        v0 = np.concatenate([np.clip(np.log(x0), llo + 1e-6, lhi - 1e-6), [0.0]])
        sol = least_squares(res, v0, bounds=(np.concatenate([llo, [-dmax]]), np.concatenate([lhi, [dmax]])), max_nfev=3000)
        if best is None or sol.cost < best['cost']:
            best = dict(x=np.exp(sol.x[:-1]), pol=pol, cost=float(sol.cost), level=level + float(sol.x[-1]),
                        status=int(sol.status))
    return best


def drivers(wdrv=bp.WOOFER, coax=None):
    return dict(w=woofer(wdrv), m=mid(coax), t=tweeter(coax))


def summary(best, drv, net=None):
    r = run(best['x'], drv, net, best['pol'])
    win = xo.db(pw_mean([r[a]['p'] for a in WINDOW]) / drv['w']['nat']) - best['level']
    m = (F > 60) & (F < 15000)
    return dict(window_dev_db=round(float(np.abs(win[m]).max()), 2), window_rms_db=round(float(np.sqrt(np.mean(win[m] ** 2))), 2),
                z_min_ohm=round(float(np.abs(r['0']['zin']).min()), 2), r=r)


NAMES = ['L1 mH', 'C1 uF', 'C2 uF', 'L2 mH', 'L3 mH', 'C3 uF', 'R3 ohm', 'Rm ohm', 'Rt ohm', 'C4 uF', 'L4 mH', 'C5 uF', 'L1b mH']


if __name__ == '__main__':
    drv = drivers()
    best = fit(drv)
    sm = summary(best, drv)
    print('level %.1f dB, polarity %s, cost %.1f, status %d' % (best['level'], best['pol'], best['cost'], best['status']),
          {n: round(float(v), 2) for n, v in zip(NAMES, best['x'])}, {k: v for k, v in sm.items() if k != 'r'})
    r = sm['r']
    lw = xo.db(pw_mean([r[a]['p'] for a in WINDOW]))
    for q in (40, 60, 100, 150, 220, 300, 500, 1000, 2000, 2800, 4000, 8000, 12000):
        i = np.argmin(abs(F - q))
        print('%6d  window %5.1f  on-axis %5.1f  60deg %5.1f  |Z| %4.1f' % (q, lw[i], xo.db(r['0']['p'])[i],
              xo.db(r['60']['p'])[i], abs(r['0']['zin'][i])))
