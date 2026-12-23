"""system.py - the whole speaker on paper: woofer box, the coax in the closed head, a passive crossover; on axis,
off axis and into the amplifier.

Sources (manufacturers' data; nothing measured here yet):
- woofer, SB23CACS45-4 (the owner's, 2026-12-23): below 400 Hz bass_pr.py (the data sheet's T/S, broken in, in 50 L
  with the radiator pair chosen in bass_options.py, the voice coil from SB's measured impedance); above 700 Hz SB
  Acoustics' measured response (sb23cacs45_4/, IEC baffle, 2.83 V / 1 m), crossfaded between (VituixCAD's Merger does
  the same); minimum phase. Why 400-700 Hz: below 500 Hz SB's response ripples by +-1.5 dB (peaks 180 and 350 Hz, dips
  238 and 400 Hz) where its impedance is smooth to 0.01 ohm, so the ripple is the measurement's (room, or SB's own
  near-field splice), not the driver's; above it the ceramic cone rises 1-3 dB toward its 4 kHz breakup, which only the
  measurement has. 400-700 Hz is where the two differ least (1.3 dB max-min; 3.5 dB at 120-190 Hz). Then the box front's textbook baffle step (one pole, f = 115 / width;
  Linkwitz, Olson), half space -> full space below it. ESTIMATE: a BEM of box and head would replace it (the TL v2
  pipeline, waveguide_bem.py, needs bempp-cl installed). The two other woofers (T/S only) stay for the bass study.
- coax mid and tweeter (SICA 5.5 C 1.5 CP, Z002810, since 2026-12-19): SICA's measured curves (since 2026-12-23;
  sica_measured.py: sica_z002810/*.frd, *.zma, minimum phase), the mid moved from SICA's 8 L vented test box into the
  closed bubble by the ratio of the two T/S models, and what the printed head adds at 0-60 degrees (TL v2 BEM,
  head_gain.json: TL v2 analysis/waveguide/gain.json at 9d32b71, copied 2026-12-23; run with the 6.5's cone, the mid's
  spread moved to the 5.5's cone by cone_spread: an ESTIMATE).
- crossover parts: xover.py. Iron-core coils for the woofer (DCR 0.06 ohm/mH, e.g. Jantzen P-Core), air-core
  1.0-1.2 mm for the coax (0.35 ohm/mH): Claude's calls, stated in the note.
- the woofer's compensation network (owner's choice, 2026-12-23): a series R-L-C across the woofer. Without it the
  low-pass coil resonates with the woofer's moving mass (Mms / Bl^2, about 730 uF) near 80 Hz and lifts the woofer by
  2.5 dB there, which no filter can do below 50 Hz (the "woofer and speaker do not match" of 2026-12-19). With it the
  coil sees a resistive load (impedance compensation: Dickason, Loudspeaker Design Cookbook).

The crossover is found as VituixCAD's optimiser would: each branch fitted to an acoustic Linkwitz-Riley target
(4th order) at the two crossover points, listening window 0-30 degrees, then the sum checked. scipy least_squares.
"""
import json, math, os, sys
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bass_pr as bp
import phase_tools as pt
import xover as xo
from xover import series, shunt, L, C, R, ser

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
PICK = 'SB23CACS45-4'          # the owner's woofer: the one with SB's measured files
SB_FRD = os.path.join(HERE, 'sb23cacs45_4', 'SB23CACS45-4.frd')
SB_ZMA = os.path.join(HERE, 'sb23cacs45_4', 'SB23CACS45-4.zma')
MERGE_HZ = (400.0, 700.0)      # the T/S model below, SB's measured response above, crossfaded in between (see woofer())
_SB = {}


def sb_coil():
    """SB's measured impedance (complex, 4.4 Hz - 3.3 kHz) fitted with Re + one resonance + K (jw/6283)^n.
    The unit SB measured was new (Fs 33.6 Hz, Qes 0.60, Re 3.65; the sheet's broken-in values are 23 Hz, 0.35, 3.3):
    only the voice coil's K and n are used, with the sheet's Re (sb23cacs45_4/SOURCES.md)."""
    if not _SB:
        f, z, ph = xo.read_curve(SB_ZMA)
        Z = z * np.exp(1j * np.radians(ph))

        def model(p):
            re, res, q, fs, k, n = p
            return re + res / (1 + 1j * q * (f / fs - fs / f)) + k * (2j * np.pi * f / 6283) ** n

        def res(p):
            d = (model(p) - Z) / np.abs(Z)
            return np.concatenate([d.real, d.imag])
        p = least_squares(res, [3.5, 45, 6, 33, 2, 0.7], bounds=([2, 1, 0.5, 15, 0.01, 0.3], [6, 200, 30, 60, 20, 1.0])).x
        re, rs_, q, fs, k, n = p
        _SB.update(Re=re, fs=fs, Qms=q, Qes=q * re / rs_, K=k, n=n, rms_pct=100 * float(np.sqrt(np.mean(res(p) ** 2))))
    return _SB


def with_measured_coil(drv):
    """the owner's woofer: the data sheet's driver with the voice coil SB measured (Re stays the sheet's)"""
    return dict(drv, ze_k=sb_coil()['K'], ze_n=sb_coil()['n']) if drv['name'] == PICK else drv


def merged_response(drv, pr, n_pr, vb_l):
    """Pressure (Pa, half space, 1 m, 2.83 V) of the owner's woofer: the T/S model up to MERGE_HZ, SB's measured
    response above, magnitudes crossfaded in dB over the band (log frequency), the model's level matched to SB's there
    (the model, with the measured voice coil, reads 0.6 dB under SB's there; below 400 Hz SB's own curve ripples by
    +-1.5 dB, the measurement's, see the top);
    minimum phase of the whole (SB's own phase is the minimum phase plus a 59 us delay: tests/test_measured.py).
    Returns the pressure on F and the level shift given to the model (dB)."""
    fq = np.logspace(0, math.log10(20000), 1500)              # from 1 Hz: the model's own bass slope goes into the phase
    r = bp.simulate(drv, vb_l, pr, n_pr, fq, ql=10.0, volts=2.83)
    ts = 20 * np.log10(np.abs(bp.RHO * 2j * np.pi * fq * r['U'] / (2 * np.pi)) / 20e-6)
    f_m, db_m, _ = xo.read_curve(SB_FRD)
    meas = np.interp(np.log10(fq), np.log10(f_m), db_m)
    band = (fq >= MERGE_HZ[0]) & (fq <= MERGE_HZ[1])
    shift = float(np.mean(meas[band] - ts[band]))
    wgt = np.clip(np.log(fq / MERGE_HZ[0]) / math.log(MERGE_HZ[1] / MERGE_HZ[0]), 0.0, 1.0)
    mag, ph = pt.on(F, pt.min_phase(fq, (1 - wgt) * (ts + shift) + wgt * meas, 24, 12))
    return 20e-6 * 10 ** (mag / 20) * np.exp(1j * np.radians(ph)), shift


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


def woofer(drv=None, pr=None, n_pr=2, vb_l=50.0, width_m=WIDTH_M):
    """the woofer in its box, full space below the box front's baffle step, at the listener (path and acoustic offset
    against the coax). The owner's woofer from SB's measured files (merged_response); the others from the T/S model
    alone, set to the data sheet's level at 400 Hz (with a plain Le the model loses too little in the coil there, so their
    bass comes out about 1.3 dB low: docs/sound-design.md section 6).
    nat, the box's own bass roll-off (the fit's target shape), comes from the same model with the voice coil a plain
    resistance: the coil's own loss above 100 Hz (1 dB at 400 Hz with the measured coil) is the crossover's to correct,
    not part of the target (2026-12-23 review: with the coil in, the target was flat from 40 Hz, where the box is 1 dB down)."""
    drv = with_measured_coil(drv or bp.WOOFERS[PICK])
    pr = pr or pr_choice(drv)
    r = bp.simulate(drv, vb_l, pr, n_pr, F, ql=10.0, volts=2.83)
    model = bp.RHO * S * r['U'] / (2 * np.pi)
    if drv['name'] == PICK:
        half, shift = merged_response(drv, pr, n_pr, vb_l)
    else:
        shift = drv['sens_2v83_db'] - float(bp.simulate(drv, vb_l, None, 0, np.array([400.0]), ql=math.inf)['spl_half_db'][0])
        half = model * 10 ** (shift / 20)
    p = half * baffle_step(width_m)
    bare = dict({k: v for k, v in drv.items() if k not in ('ze_k', 'ze_n')}, Le=0.0)       # the coil a plain Re
    box = np.abs(bp.simulate(bare, vb_l, pr, n_pr, F, ql=10.0, volts=2.83)['U'] * F)
    nat = np.where(F < 400, np.minimum(box / box[np.argmin(abs(F - 400))], 1.0), 1.0)
    extra = math.hypot(LISTEN_M, SPACING_M) - LISTEN_M + WOOFER_BEHIND_M
    return dict(p=p * np.exp(-1j * W * extra / C0), z=r['Z'], xd_per_v=r['xd_mm'] / 2.83, sim=r, nat=nat, half=half,
                model_shift_db=shift, drv=drv)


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
GAIN = json.load(open(os.path.join(HERE, 'head_gain.json')))     # TL v2's BEM of the head (see the top)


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
    """Re + K (jw/6283)^n fitted to SICA's free-air impedance (measured where SICA sent it), 150 Hz - 6 kHz (as TL v2)."""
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
    """the coax's mid in the bubble: SICA's curve (xo.sica_file) moved from SICA's vented test box into the closed bubble by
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
    path = xo.sica_file(code, 'tweeter', 'frd')
    f0 = float(xo.read_curve(path)[0][0])                              # where the file starts (measured 423 Hz, traced 700)
    pub = xo.on_grid(F, path, 'frd')
    pub = np.where(F < f0, pub * (F / f0) ** 4, pub)                   # below the data: falls off (it is filtered anyway)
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
    """x: woofer series L1 mH, shunt C1 uF, and across the woofer the compensation network Rz ohm + Lz mH (iron core) +
    Cz uF in series; mid series C2 uF, shunt L2 mH, series L3 mH, shunt C3 uF + R3, series Rm; tweeter series Rt, C4 uF,
    shunt L4 mH, C5 uF. (A 3rd-order woofer low-pass, option B until 2026-12-23, lifted 60 Hz by 4 dB: removed.)"""
    l1, c1, c2, l2, l3, c3, r3, rm, rt, c4, l4, c5, rz, lz, cz = x
    w = [series(L(l1 * 1e-3, K_IRON * l1)), shunt(C(c1 * 1e-6)), shunt(ser(R(rz), L(lz * 1e-3, K_IRON * lz), C(cz * 1e-6)))]
    m = [series(R(rm)), series(C(c2 * 1e-6)), shunt(L(l2 * 1e-3, K_AIR * l2)), series(L(l3 * 1e-3, K_AIR * l3)),
         shunt(ser(C(c3 * 1e-6), R(r3)))]
    t = [series(R(rt)), series(C(c4 * 1e-6)), shunt(L(l4 * 1e-3, K_AIR * l4)), series(C(c5 * 1e-6))]
    return w, m, t


# Start: textbook LR2 at 220 Hz for a 4 ohm woofer (L = 2R/w, C = 1/(2Rw)), SICA's values in the coax network, and the
# compensation network the first test found (2026-12-23: 4.8 ohm, 13 mH, 650 uF, tuned to 54 Hz)
X0 = [5.5, 100.0, 100.0, 6.0, 1.6, 4.7, 3.3, 1.0, 4.0, 2.2, 0.36, 4.7, 4.8, 13.0, 650.0]
LO = [1.0, 20, 20, 0.5, 0.2, 0.5, 0.5, 0.01, 0.01, 0.5, 0.05, 0.5, 0.5, 1.0, 50.0]
HI = [8.0, 330, 330, 12, 3, 20, 10, 20, 10, 15, 1.5, 20, 30.0, 60.0, 3000.0]     # Rm to 20 ohm (2026-12-23: 10.3 wanted)
Z_MIN = 3.2               # ohm, 80 % of 4 (IEC 60268-5): dips below it are penalised. Since the compensation network
                          # (2026-12-23) only the dip just below the box's tuning (about 27 Hz) stays under it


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


def fit(drv, f_lo=220.0, f_hi=3000.0, level=None, net=None, x0=None, lo=None, hi=None, pols=None, free_level=True, flat_from=30.0):
    """All parts at once, as VituixCAD's optimiser: the listening-window sum (0-30 deg, power average) flat at
    `level` over the box's own bass roll-off, flat_from (30 Hz since 2026-12-23: the bass must follow the woofer's own
    from there; 40 Hz before) to 16 kHz. No branch may exceed a 12 dB/oct Linkwitz-Riley
    slope (24 dB/oct for the tweeter) by more than 6 dB away from its band, and the load may not dip below Z_MIN.
    The woofer's filter lifts the woofer by about 0.65 dB at 23 Hz, below the box's tuning: forbidding that (tried
    2026-12-23, plan rulings) costs a worse bass from 30 to 300 Hz (-1.27 against -0.73 dB), a lower load (2.74 against
    2.98 ohm) and three times the compensation capacitor (1760 uF), and gains no maximum output (travel per dB does not
    depend on the filter), so it is allowed.
    Both crossover points are pinned (see pins). Every polarity pairing of mid and tweeter is tried; the best
    one is returned. free_level: the system's level may be up to 4 dB below `level` (the woofer's own full-space
    level), never above it: the coax is padded down to the woofer, and no filter may lift the woofer (2026-12-23:
    allowed 4 dB above, the fit sat 2.2 dB above and reached it at 80 Hz through the coil's resonance with the cone)."""
    net = net or networks_a
    x0, lo, hi = x0 or X0, lo or LO, hi or HI
    level = default_level(drv) if level is None else level
    nat = drv['w']['nat']
    # the system's loudness is fitted too (free_level, up to 4 dB under the woofer's own level): the owner does not
    # need sensitivity
    lr2 = lambda fc, kind: ((1 / (1 + S / (2 * np.pi * fc))) ** 2 if kind == 'lp'
                            else ((S / (2 * np.pi * fc)) / (1 + S / (2 * np.pi * fc))) ** 2)
    shapes = [lr2(f_lo, 'lp') * nat, lr2(f_lo, 'hp') * lr2(f_hi, 'lp'), lr4(f_hi, 'hp')]
    away = [F > 4 * f_lo, (F < f_lo / 4) | (F > 4 * f_hi), F < f_hi / 4]
    ms = (F > flat_from) & (F < 16000)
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
        dlo = -4.0 if free_level else -1e-6
        v0 = np.concatenate([np.clip(np.log(x0), llo + 1e-6, lhi - 1e-6), [-1e-7]])
        sol = least_squares(res, v0, bounds=(np.concatenate([llo, [dlo]]), np.concatenate([lhi, [0.0]])), max_nfev=3000)
        if best is None or sol.cost < best['cost']:
            best = dict(x=np.exp(sol.x[:-1]), pol=pol, cost=float(sol.cost), level=level + float(sol.x[-1]),
                        status=int(sol.status))
    return best


def drivers(wdrv=None, coax=None):
    return dict(w=woofer(wdrv), m=mid(coax), t=tweeter(coax))


def summary(best, drv, net=None):
    r = run(best['x'], drv, net, best['pol'])
    win = xo.db(pw_mean([r[a]['p'] for a in WINDOW]) / drv['w']['nat']) - best['level']
    m = (F > 60) & (F < 15000)
    return dict(window_dev_db=round(float(np.abs(win[m]).max()), 2), window_rms_db=round(float(np.sqrt(np.mean(win[m] ** 2))), 2),
                z_min_ohm=round(float(np.abs(r['0']['zin']).min()), 2), r=r)


NAMES = ['L1 mH', 'C1 uF', 'C2 uF', 'L2 mH', 'L3 mH', 'C3 uF', 'R3 ohm', 'Rm ohm', 'Rt ohm', 'C4 uF', 'L4 mH', 'C5 uF', 'Rz ohm',
         'Lz mH', 'Cz uF']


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
