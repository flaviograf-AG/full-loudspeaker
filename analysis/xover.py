"""xover.py - passive crossover networks: a ladder of series and shunt parts in front of each driver, several branches
on one amplifier, summed as complex pressures.

The solver is the textbook chain (ABCD) matrix of a two-port ladder: a few lines of complex algebra, the same thing
VituixCAD and XSim do internally (both installed, GUI only, no scripting, so they stay the owner's cross-check and
the tool for the final crossover from measurements). It is checked against closed forms and against SICA's own
crossover for each coax, which SICA measured (data sheet p. 3, traced by sica_trace.py).

Prior art checked: VituixCAD, XSim (installed; no scripting), loudspeaker-sim's crossover.rs (owner's; ladder of
fixed topologies driving T/S models, cannot take traced FRD/ZMA per branch from a script), lcapy / PySpice
(not installed; symbolic / SPICE, far more than a ladder needs).
"""
import json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def sica_file(code, part, kind, measured=True):
    """a SICA driver file: the measured one where SICA sent it (analysis/sica_<code>/<code>_<part>.<kind>, written by
    sica_measured.py; the 5.5 since 2026-12-23), else the one traced from the data sheet (<code>_<part>_traced.<kind>,
    sica_trace.py). measured=False: always the traced one."""
    folder = os.path.join(HERE, 'sica_' + code.lower())
    path = os.path.join(folder, '%s_%s.%s' % (code, part, kind))
    return path if measured and os.path.exists(path) else os.path.join(folder, '%s_%s_traced.%s' % (code, part, kind))


# ---------- parts: each is a function of frequency returning a complex impedance
def R(r):
    return lambda f: np.full(np.shape(f), r, dtype=complex)


def L(l, dcr=0.0):
    return lambda f: dcr + 2j * np.pi * np.asarray(f) * l


def C(c, esr=0.0):
    return lambda f: esr + 1 / (2j * np.pi * np.asarray(f) * c)


def ser(*parts):
    return lambda f: sum(p(f) for p in parts)


def par(*parts):
    return lambda f: 1 / sum(1 / p(f) for p in parts)


def series(z):
    return ('series', z)


def shunt(z):
    return ('shunt', z)


def ladder(net, zload, f):
    """Voltage transfer to the load (h = V_load / V_in) and input impedance of a ladder ending in zload."""
    f = np.asarray(f, dtype=float)
    a, b = np.ones(f.shape, complex), np.zeros(f.shape, complex)
    c, d = np.zeros(f.shape, complex), np.ones(f.shape, complex)
    for kind, zf in net:
        z = zf(f)
        if kind == 'series':
            b, d = a * z + b, c * z + d
        else:
            y = 1 / z
            a, c = a + b * y, c + d * y
    zl = np.asarray(zload, dtype=complex)
    return dict(h=1 / (a + b / zl), zin=(a * zl + b) / (c * zl + d))


def system(branches, f, rs=0.05):
    """Branches on one amplifier of source resistance rs (amplifier + cable). Each branch: net, zload (driver
    impedance) and p (complex pressure of the bare driver at the voltage its curve was measured with, 'vref').
    Returns the summed pressure at that same amplifier voltage, each branch's share, and the load on the amplifier."""
    parts = [ladder(b['net'], b['zload'], f) for b in branches]
    zin = 1 / sum(1 / r['zin'] for r in parts)
    v = zin / (zin + rs)
    each = [b['p'] * r['h'] * v for b, r in zip(branches, parts)]
    return dict(p=sum(each), each=each, zin=zin)


# ---------- driver files (FRD: Hz, dB, deg; ZMA: Hz, ohm, deg; lines starting with * are comments)
def read_curve(path):
    rows = [l.split() for l in open(path, encoding='utf-8') if l.strip() and not l.startswith('*')]
    a = np.array(rows, dtype=float)
    return a[:, 0], a[:, 1], a[:, 2]


def on_grid(f, path, kind):
    """Complex value of an FRD (dB, deg -> pressure in Pa) or ZMA (ohm, deg) on the grid f (phase unwrapped first)."""
    q, mag, ph = read_curve(path)
    lg = np.log10(f)
    m = np.interp(lg, np.log10(q), mag)
    p = np.radians(np.interp(lg, np.log10(q), np.unwrap(np.radians(ph)) * 180 / np.pi))
    if kind == 'frd':
        m = 20e-6 * 10 ** (m / 20)
    return m * np.exp(1j * p)


def db(p):
    return 20 * np.log10(np.abs(p) / 20e-6 + 1e-30)


# SICA's own crossover for each coax (data sheet p. 3): woofer coil mH; tweeter series R ohm, C uF, shunt coil mH, C uF
SICA_XOVER = {'Z004102': dict(lw=1.6, rt=3.3, c1=2.2),      # ZC04102, 27/06/2023
              'Z002810': dict(lw=1.5, rt=5.6, c1=1.5)}      # ZC02810, 27/06/2023; both: woofer shunt 4.7 uF + 3.3 ohm,
                                                            # tweeter shunt coil 0.36 mH, then 4.7 uF


def sica_check(code, dcr_coil=0.5):
    """SICA's crossover for the coax on SICA's traced driver curves, against SICA's traced measurement of it (both from
    the same data sheet, so the traced files even where measured ones exist).
    The tweeter's acoustic offset against the woofer is not in the traced (minimum-phase) curves, so it is fitted to
    the measured sum; it is returned with the errors."""
    f = np.logspace(math.log10(300), math.log10(15000), 200)
    pw, pt = (on_grid(f, sica_file(code, part, 'frd', measured=False), 'frd') for part in ('woofer', 'tweeter'))
    zw, zt = (on_grid(f, sica_file(code, part, 'zma', measured=False), 'zma') for part in ('woofer', 'tweeter'))
    x = SICA_XOVER[code]
    woofer = [series(L(x['lw'] * 1e-3, dcr_coil)), shunt(ser(C(4.7e-6), R(3.3)))]
    tweeter = [series(R(x['rt'])), series(C(x['c1'] * 1e-6)), shunt(L(0.36e-3, 0.2)), series(C(4.7e-6))]
    cur = json.load(open(os.path.join(HERE, 'sica_' + code.lower(), 'curves.json')))['curves']
    meas = {k: np.interp(np.log10(f), np.log10(cur[k][0]), cur[k][1]) for k in ('sys_woofer', 'sys_tweeter', 'sys_sum')}
    best = None
    for pol in (1, -1):
        for dt in np.arange(-150e-6, 150.1e-6, 2e-6):
            pt_d = pol * pt * np.exp(-2j * np.pi * f * dt)
            r = system([dict(net=woofer, zload=zw, p=pw), dict(net=tweeter, zload=zt, p=pt_d)], f, rs=0.0)
            m = (f > 600) & (f < 12000) & (meas['sys_sum'] > 65)
            e = float(np.sqrt(np.mean((db(r['p'])[m] - meas['sys_sum'][m]) ** 2)))
            if best is None or e < best[0]:
                best = (e, pol, dt, r)
    e, pol, dt, r = best
    mw = (meas['sys_woofer'] > 65) & (f < 5000)
    mt = (meas['sys_tweeter'] > 65) & (f > 1500)
    rms = lambda a, b, m: float(np.sqrt(np.mean((a[m] - b[m]) ** 2)))
    return dict(woofer_rms_db=rms(db(r['each'][0]), meas['sys_woofer'], mw),
                woofer_max_db=float(np.max(np.abs(db(r['each'][0])[mw] - meas['sys_woofer'][mw]))),
                tweeter_rms_db=rms(db(r['each'][1]), meas['sys_tweeter'], mt),
                sum_rms_db=e, tweeter_polarity=pol, tweeter_delay_us=round(dt * 1e6, 1),
                f=f, sim=r, meas=meas)
