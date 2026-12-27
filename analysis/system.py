"""system.py - the whole speaker on paper: woofer box, the coax in the closed head, a passive crossover; on axis,
off axis and into the amplifier.

Sources (manufacturers' data; nothing measured here yet):
- woofer, SB23MFCL45-4 (the owner's since 2026-12-27; the SB23CACS45-4 until then, kept for comparison): below 400 Hz
  bass_pr.py (the data sheet's T/S, broken in, in 50 L with two SB20PFCR-00, 35 g added to each), above 700 Hz SB
  Acoustics' response (for this woofer read off the data sheet's chart, sb23mfcl45_4/; IEC baffle, 2.83 V / 1 m),
  crossfaded between (VituixCAD's Merger does the same); minimum phase. Below 500 Hz SB's response ripples by +-2 dB where
  its impedance is smooth, so the ripple is the measurement's, not the driver's. The load on the crossover uses the voice
  coil fitted to SB's impedance; the level uses the sheet's plain Le (merged_response says why). Then the step of the box
  with the Q head on it, half space -> full space, from the boundary-element run (head_bem.py, in .venv-bem;
  head_gain.json's woofer_box, read by box_step() below; USE_HEAD). The two other woofers (T/S only) stay for the bass study.
- coax mid and tweeter (SICA 5.5 C 1.5 CP, Z002810, since 2026-12-19): SICA's measured curves (since 2026-12-23;
  sica_measured.py: sica_z002810/*.frd, *.zma, minimum phase), the mid moved from SICA's 8 L vented test box into the
  closed bubble by the ratio of the two T/S models; off axis, SICA's polar plots (data sheet page 2, read by
  sica_trace.py into sica_z002810/polar.json; since 2026-12-24): level only, no extra delay off axis. IN THE FIT since
  the crossover refit of 2026-12-25: what the printed head itself does to the response and its spread, simulated for the
  Q head (head_gain.json, 2026-12-25; head_gain() below, USE_HEAD); to be confirmed by measuring the built speaker.
- crossover parts: xover.py. Iron-core coils for the woofer (DCR 0.06 ohm/mH, e.g. Jantzen P-Core), air-core
  1.0-1.2 mm for the coax (0.35 ohm/mH): Claude's calls, stated in the note.
- the resistor Rw in series with the woofer's coil (owner, 2026-12-27: "will be series resistor"). The low-pass coil
  resonates with the woofer's moving mass (Mms / Bl^2, about 640 uF; 730 for the SB23CACS45-4) near 75 Hz and would lift
  the woofer there; Rw damps it. Until then a series R-L-C across the woofer did (2026-12-23): it follows the box's
  roll-off more closely (within 0.4 dB against about 3) for about EUR 68 more a speaker. That lower-cost option had not
  been tried or shown to the owner (tasks/lessons.md, 2026-12-27).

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
# the woofer's centre below the coax's and its acoustic centre behind the coax's: from the head's layout (head/layout.py
# WOOFER_Z and acoustic_offset_mm), read there so the two cannot drift apart. The Q head: 232 mm (287 until 2026-12-24, a typed-in
# copy); 31.4 mm with the SB23MFCL45-4, flush in the baffle and its motor 21 mm deeper than the SB23CACS45-4's (1.55 mm until 2026-12-27).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'head'))
import layout as _layout                                       # noqa: E402
SPACING_M = (_layout.Z4 - _layout.WOOFER_Z) / 1000.0
WOOFER_BEHIND_M = _layout.acoustic_offset_mm() / 1000.0
LISTEN_M = 3.0
K_IRON, K_AIR = 0.06, 0.35  # coil resistance per mH

# ---------- woofer
PR_MODEL = 'SB20PFCR-00'
# Added mass per radiator: bass_options.best_tuning (flattest deepest tuning, cached), or what is set here. SB23MFCL45-4: 35 g
# (owner, 2026-12-27: "keep the sb radiators"). best_tuning goes on to 65 g, which takes 1 dB from 40 Hz and from the loudest
# level there for depth below 30 Hz; at 35 g the box keeps the 29.6 Hz tuning it was designed round.
PR_ADDED_G = {'SB23MFCL45-4': 35.0}
_PR = {}
PICK = 'SB23MFCL45-4'          # the owner's woofer
CERAMIC = 'SB23CACS45-4'       # the owner's until 2026-12-27; kept for the comparison (sound_design.py)
# SB's curves: name -> (response, impedance, does the impedance file carry a phase)
SB_FILES = {PICK: (os.path.join(HERE, 'sb23mfcl45_4', 'SB23MFCL45-4_traced.frd'),
                   os.path.join(HERE, 'sb23mfcl45_4', 'SB23MFCL45-4_traced.zma'), False),
            CERAMIC: (os.path.join(HERE, 'sb23cacs45_4', 'SB23CACS45-4.frd'),
                      os.path.join(HERE, 'sb23cacs45_4', 'SB23CACS45-4.zma'), True)}
MERGE_HZ = (400.0, 700.0)      # the T/S model below, SB's response above, crossfaded in between (see woofer())
_SB = {}


def sb_coil(name=PICK):
    """SB's impedance fitted with Re + one resonance + K (jw/6283)^n; only the voice coil's K and n are used, with the
    sheet's Re. SB23CACS45-4: complex, 4.4 Hz - 3.3 kHz; the unit was new (Fs 33.6 Hz, Qes 0.60, Re 3.65; the sheet's
    broken-in values are 23 Hz, 0.35, 3.3: sb23cacs45_4/SOURCES.md). SB23MFCL45-4: the magnitude traced from the sheet,
    60 Hz - 5 kHz, with the peak read off the same chart (75.5 ohm at 29.4 Hz) held."""
    if name not in _SB:
        f, z, ph = xo.read_curve(SB_FILES[name][1])
        coil_ = lambda k, n: k * (2j * np.pi * f / 6283) ** n
        peak = lambda res, q, fs: res / (1 + 1j * q * (f / fs - fs / f))
        if SB_FILES[name][2]:
            Z = z * np.exp(1j * np.radians(ph))
            err = lambda p: (p[0] + peak(p[1], p[2], p[3]) + coil_(p[4], p[5]) - Z) / np.abs(Z)
            res = lambda p: np.concatenate([err(p).real, err(p).imag])
            p = least_squares(res, [3.5, 45, 6, 33, 2, 0.7], bounds=([2, 1, 0.5, 15, 0.01, 0.3], [6, 200, 30, 60, 20, 1.0])).x
        else:
            full = lambda q: (q[0], 75.5 - q[0], q[1], 29.4, q[2], q[3])
            res = lambda q: np.abs(q[0] + peak(75.5 - q[0], q[1], 29.4) + coil_(q[2], q[3])) / z - 1
            p = full(least_squares(res, [3.5, 7, 5, 0.7], loss='soft_l1', f_scale=0.02,
                                   bounds=([2, 0.5, 0.01, 0.3], [6, 30, 20, 1.0])).x)
            res = lambda p_, r_=res: r_((p_[0], p_[2], p_[4], p_[5]))
        re, rs_, q, fs, k, n = p
        _SB[name] = dict(Re=re, fs=fs, Qms=q, Qes=q * re / rs_, K=k, n=n, rms_pct=100 * float(np.sqrt(np.mean(res(p) ** 2))))
    return _SB[name]


def with_measured_coil(drv):
    """a woofer with SB's curves: the data sheet's driver with the voice coil SB measured (Re stays the sheet's)"""
    return dict(drv, ze_k=sb_coil(drv['name'])['K'], ze_n=sb_coil(drv['name'])['n']) if drv['name'] in SB_FILES else drv


def merged_response(drv, pr, n_pr, vb_l):
    """Pressure (Pa, half space, 1 m, 2.83 V) of a woofer with SB's curves: the T/S model up to MERGE_HZ, SB's response
    above, magnitudes crossfaded in dB over the band (log frequency), the model's level matched to SB's there; minimum
    phase of the whole (SB's own phase, where it gives one, is the minimum phase plus a delay: tests/test_measured.py).
    The model here takes the sheet's plain Le, not the coil fitted to the impedance (since 2026-12-27). SB's responses fall
    from 100 to 700 Hz as the plain Le says (the difference is -0.4 to -0.9 dB in every band, for both woofers); the fitted
    coil loses too much at 500 Hz (the MFCL's 5 dB against about 2), and matching there would lift the whole bass by the
    error. Until then the ceramic's bass sat 1.5 dB higher this way.
    Returns the pressure on F and the level shift given to the model (dB)."""
    drv = {k: v for k, v in drv.items() if k not in ('ze_k', 'ze_n')}
    fq = np.logspace(0, math.log10(20000), 1500)              # from 1 Hz: the model's own bass slope goes into the phase
    r = bp.simulate(drv, vb_l, pr, n_pr, fq, ql=10.0, volts=2.83)
    ts = 20 * np.log10(np.abs(bp.RHO * 2j * np.pi * fq * r['U'] / (2 * np.pi)) / 20e-6)
    f_m, db_m, _ = xo.read_curve(SB_FILES[drv['name']][0])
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
        added = PR_ADDED_G[drv['name']] if drv['name'] in PR_ADDED_G else bo.best_tuning(pr, drv)[0]
        _PR[drv['name']] = dict(sd_cm2=pr['sd_cm2'], mms_g=pr['mms0_g'] + added, cms_mm_per_n=pr['cms_mm_per_n'], qms=pr['qms'])
    return _PR[drv['name']]


def baffle_step(width_m=WIDTH_M):
    """the textbook baffle step (one pole, f = 115 / width; Linkwitz, Olson): half space -> full space. Used for the bass
    study's other box widths; the owner's box takes box_step() instead"""
    w0 = 2 * np.pi * 115.0 / width_m
    return (S / w0 + 0.5) / (S / w0 + 1)


# The printed head and the box, by the boundary-element method (head_bem.py, fitted by head_gain.py; 2026-12-24). None if
# head_gain.json is missing; USE_HEAD = False switches it off (the model as it was before, for comparison).
_HG = os.path.join(HERE, 'head_gain.json')
HEAD = json.load(open(_HG, encoding='utf-8')) if os.path.exists(_HG) else None
USE_HEAD = True    # on since the crossover refit of 2026-12-25 (the fit before it, 2026-12-24, had it off)


def _curve(f, db, later, f0=None, db0=None):
    """a complex gain on F from dB and degrees-later on frequencies f (interpolated on log f, held beyond the ends); with f0,
    one more point below (db0, 0 degrees): where the gain must end at the lowest frequencies"""
    f, db, later = list(f), list(db), list(later)
    if f0 is not None:
        f, db, later = [f0] + f, [db0] + db, [0.0] + later
    x = np.log10(f)
    return 10 ** (np.interp(np.log10(F), x, db) / 20) * np.exp(-1j * np.radians(np.interp(np.log10(F), x, later)))


def head_gain(part, ang, plane='side'):
    """what the printed head adds to SICA's measured curve for part 'woofer' (the coax's mid, SICA's word) or 'tweeter', at
    angle ang in plane 'side', 'up' or 'down': the head (on the box below 1.35 kHz) against SICA's test box at the same angle,
    the mean of eight descriptions of the cone (head_gain.py). Towards 20 Hz both radiate alike (0 dB); above 8 kHz it fades
    to 0 dB by 10 kHz (not computed: the driver beams there and the edge gets little sound). 1 when switched off."""
    if HEAD is None or not USE_HEAD:
        return np.ones_like(F, dtype=complex)
    h = HEAD[part]
    return _curve(h['freq_hz'], h['ratio_db'][plane][str(int(ang))], h['ratio_later_deg'][plane][str(int(ang))], 20.0, 0.0)


def box_step(plane='side', ang=0):
    """the woofer on the box with the head on it, against the same woofer (a flat piston) in an endless wall: the box's own
    step from half space to full space, by the boundary-element method (60 Hz - 1.35 kHz, held above; towards 20 Hz it ends at
    -6.02 dB, the exact low-frequency limit). The one-pole baffle_step when switched off."""
    if HEAD is None or not USE_HEAD:
        return baffle_step(WIDTH_M)
    h = HEAD['woofer_box']
    return _curve(h['freq_hz'], h['box_step_db'][plane][str(int(ang))], h['box_step_later_deg'][plane][str(int(ang))],
                  20.0, 20 * math.log10(0.5))


def woofer(drv=None, pr=None, n_pr=2, vb_l=50.0, width_m=WIDTH_M):
    """the woofer in its box, full space below the box front's baffle step, at the listener (path and acoustic offset
    against the coax). The woofers with SB's curves (SB_FILES) by merged_response; the others from the T/S model
    alone, set to the data sheet's level at 400 Hz (with a plain Le the model loses too little in the coil there, so their
    bass comes out about 1.3 dB low: docs/sound-design.md section 6).
    nat, the box's own bass roll-off (the fit's target shape), comes from the same model with the voice coil a plain
    resistance: the coil's own loss above 100 Hz (1 dB at 400 Hz with the measured coil) is the crossover's to correct,
    not part of the target (2026-12-23 review: with the coil in, the target was flat from 40 Hz, where the box is 1 dB down)."""
    drv = with_measured_coil(drv or bp.WOOFERS[PICK])
    pr = pr or pr_choice(drv)
    r = bp.simulate(drv, vb_l, pr, n_pr, F, ql=10.0, volts=2.83)
    model = bp.RHO * S * r['U'] / (2 * np.pi)
    if drv['name'] in SB_FILES:
        half, shift = merged_response(drv, pr, n_pr, vb_l)
    else:
        shift = drv['sens_2v83_db'] - float(bp.simulate(drv, vb_l, None, 0, np.array([400.0]), ql=math.inf)['spl_half_db'][0])
        half = model * 10 ** (shift / 20)
    p = half * (box_step() if width_m == WIDTH_M else baffle_step(width_m))
    bare = dict({k: v for k, v in drv.items() if k not in ('ze_k', 'ze_n')}, Le=0.0)       # the coil a plain Re
    box = np.abs(bp.simulate(bare, vb_l, pr, n_pr, F, ql=10.0, volts=2.83)['U'] * F)
    nat = np.where(F < 400, np.minimum(box / box[np.argmin(abs(F - 400))], 1.0), 1.0)
    behind = WOOFER_BEHIND_M if drv['name'] == PICK else _layout.acoustic_offset_mm(drv['name']) / 1000.0
    extra = math.hypot(LISTEN_M, SPACING_M) - LISTEN_M + behind
    return dict(p=p * np.exp(-1j * W * extra / C0), z=r['Z'], xd_per_v=r['xd_mm'] / 2.83, sim=r, nat=nat, half=half,
                model_shift_db=shift, drv=drv)


# ---------- the coax: the owner's SICA 5.5 C 1.5 CP (Z002810, chosen 2026-12-19). T/S from SICA's data sheet (driver
# page dated 14/12/23; the same on SICA's product page); SICA's vented test box from page 1.
COAXES = {
    'Z002810': dict(name='SICA 5.5 C 1.5 CP', Re=5.1, Le=0.50e-3, Bl=7.89, Mms=10.6e-3, Cms=621e-6, Qms=4.67, Sd=78.5e-4,
                    fs=62.0, test_box_l=8.0, test_fb_hz=68.0),
}
for _c in COAXES.values():
    _c['Rms'] = 2 * np.pi * _c['fs'] * _c['Mms'] / _c['Qms']
COAX = 'Z002810'
# The bubble's net air: the closed head as built (head/closed_head_report.json, net_l), read from the build's report so
# the two cannot drift apart
BUBBLE_L = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'head',
                                       'closed_head_report.json'), encoding='utf-8'))['bubble']['net_l']
POLAR = json.load(open(os.path.join(HERE, 'sica_' + COAX.lower(), 'polar.json'), encoding='utf-8'))   # SICA's polar plots


def polar_gain(part, ang):
    """SICA's polar plot (data sheet page 2) for part 'woofer' (the coax's mid) or 'tweeter': the level at angle ang
    (degrees, either side) against on axis, on F. SICA plots five frequencies an octave apart; between them the level
    in dB is interpolated on log f, beyond them held. Level only: SICA gives no phase, so no extra delay off axis."""
    p = POLAR[part]
    at = [np.interp(abs(float(ang)), POLAR['angle_deg'], p['db'][str(h)]) for h in p['hz']]
    return 10 ** (np.interp(np.log10(F), np.log10(p['hz']), at) / 20)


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
    the ratio of the two T/S models; off axis SICA's polar plot (polar_gain). u: cone velocity in the bubble."""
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
    return dict(p={a: base * polar_gain('woofer', a) * head_gain('woofer', a) for a in ANGLES}, z=z_b, u=u_b)


def tweeter(code=None):
    code = code or COAX
    path = xo.sica_file(code, 'tweeter', 'frd')
    f0 = float(xo.read_curve(path)[0][0])                              # where the file starts (measured 423 Hz, traced 700)
    pub = xo.on_grid(F, path, 'frd')
    pub = np.where(F < f0, pub * (F / f0) ** 4, pub)                   # below the data: falls off (it is filtered anyway)
    z = xo.on_grid(F, xo.sica_file(code, 'tweeter', 'zma'), 'zma')
    return dict(p={a: pub * polar_gain('tweeter', a) * head_gain('tweeter', a) for a in ANGLES}, z=z)


# ---------- targets and networks
def lr4(fc, kind):
    s = S / (2 * np.pi * fc)
    b2 = 1 / (s * s + math.sqrt(2) * s + 1)
    return b2 * b2 if kind == 'lp' else (s * s * b2) ** 2


def pw_mean(ps):
    return np.sqrt(np.mean([np.abs(p) ** 2 for p in ps], axis=0))


def networks_a(x):
    """x: woofer series L1 mH, shunt C1 uF; mid series Rm, C2 uF, shunt L2 mH, series L3 mH, shunt C3 uF; tweeter series Rt,
    C4 uF, shunt L4 mH, C5 uF; and Rw ohm, in series after the woofer's L1
    (in this order the amplifier's + stays at the board's back edge: box/board_layout.py). 12 parts (owner, 2026-12-27; 14
    with the compensation network across the woofer in place of Rw). (A 3rd-order woofer low-pass, option B until 2026-12-23, lifted
    60 Hz by 4 dB: removed.)"""
    l1, c1, c2, l2, l3, c3, rm, rt, c4, l4, c5, rw = x
    w = [series(L(l1 * 1e-3, K_IRON * l1)), series(R(rw)), shunt(C(c1 * 1e-6))]
    m = [series(R(rm)), series(C(c2 * 1e-6)), shunt(L(l2 * 1e-3, K_AIR * l2)), series(L(l3 * 1e-3, K_AIR * l3)),
         shunt(C(c3 * 1e-6))]
    t = [series(R(rt)), series(C(c4 * 1e-6)), shunt(L(l4 * 1e-3, K_AIR * l4)), series(C(c5 * 1e-6))]
    return w, m, t


# Start: textbook LR2 at 220 Hz for a 4 ohm woofer (L = 2R/w, C = 1/(2Rw)), SICA's values in the coax network, 1.5 ohm in Rw.
# Rw to 1.5 ohm: more would damp the bass a little better, but the fit takes it from the level and it all turns to heat
X0 = [5.5, 200.0, 50.0, 6.0, 1.6, 4.7, 5.0, 5.0, 2.7, 0.15, 15.0, 1.4]
LO = [1.0, 20, 20, 0.5, 0.2, 0.5, 0.01, 0.01, 0.5, 0.10, 0.5, 0.01]
# L4 (the tweeter's shunt coil) from 0.10 mH (0.05 until the refit of 2026-12-25): with the head in the model the fit
# took it to 0.063 mH, a shunt of 3 ohm at 8 kHz, for no gain (window rms 0.77 dB either way); with stocked parts that
# put 71 W of a 100 W sine in Rt (20 W) at 8 kHz against 28 W, and left the window less flat (worst 2.33 against
# 2.15 dB). From 0.10 the tweeter's network comes out as before: 4.3 ohm, 2.7 uF, 0.12 mH, 18 uF (scratch study).
HI = [8.0, 330, 330, 12, 3, 20, 20, 10, 15, 1.5, 20, 1.5]     # Rm to 20 ohm (2026-12-23: 10.3 wanted)
XO_MIN_HZ = 3000.0        # SICA's minimum crossover for the 5.5's tweeter (product page: "HF recommended crossover 3.0 kHz")
XO_HI_HZ = 3150.0         # the mid-tweeter pins: a sixteenth of an octave above it, so that rounding to stocked parts
                          # (+-1/50 octave, parts_round) keeps the crossing at XO_MIN_HZ or above (owner, 2026-12-24)
XO_MARGIN_DB = 0.5        # see fit(): below XO_MIN_HZ the tweeter stays this much under the mid
Z_MIN = 3.2               # ohm, 80 % of 4 (IEC 60268-5): dips below it are penalised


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


def fit(drv, f_lo=220.0, f_hi=XO_HI_HZ, level=None, net=None, x0=None, lo=None, hi=None, pols=None, free_level=True, flat_from=30.0):
    """All parts at once, as VituixCAD's optimiser: the listening-window sum (0-30 deg, power average) flat at
    `level` over the box's own bass roll-off, flat_from (30 Hz since 2026-12-23: the bass must follow the woofer's own
    from there; 40 Hz before) to 16 kHz. No branch may exceed a 12 dB/oct Linkwitz-Riley
    slope (24 dB/oct for the tweeter) by more than 6 dB away from its band, and the load may not dip below Z_MIN.
    Both crossover points are pinned (see pins), and the mid-tweeter one may not fall below f_hi. Every polarity pairing of mid and tweeter is tried; the best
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
    # and below f_hi the tweeter stays XO_MARGIN_DB under the mid: the two meet at f_hi or above, never below SICA's
    # minimum (owner, 2026-12-24; the pins alone let the fit settle at 2.96 kHz, and with no margin it stayed there)
    below = (F > XO_MIN_HZ / 2) & (F < XO_MIN_HZ)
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
            tw_over = 20 * np.log10(pw_mean([r[a]['each'][2] for a in WINDOW]) / pw_mean([r[a]['each'][1] for a in WINDOW]))
            out.append(np.clip(tw_over + XO_MARGIN_DB, 0, None)[below] * 4)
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


NAMES = ['L1 mH', 'C1 uF', 'C2 uF', 'L2 mH', 'L3 mH', 'C3 uF', 'Rm ohm', 'Rt ohm', 'C4 uF', 'L4 mH', 'C5 uF', 'Rw ohm']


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
