"""bass_pr.py - the woofer box with passive radiators: response, excursions and impedance.

Model: Small, "Passive-Radiator Loudspeaker Systems", JAES 22 (1974), the lumped circuit of driver, box air,
box leakage and passive radiator; voltage drive; output into half space at 1 m. It is the same circuit as the
owner's simulator (`loudspeaker-sim/solver/src/passive_radiator.rs`), which is used to cross-check it
(`tests/test_bass_pr.py`). This file exists because that simulator reports no radiator excursion, which decides
the choice of radiator here, and holds only one radiator.

Prior art checked: loudspeaker-sim (owner's, reused as the reference, see above); WinISD (installed; GUI only, the
owner's own cross-check); Hornresp (no passive-radiator model in the workspace's reimplementation). The closed forms in
the tests are Small 1972 (sealed) and Thiele 1961 (vented).

Units in the driver and radiator dicts are the data-sheet ones (Hz, L, cm2, mm, mm/N, g, ohm, mH).
"""
import math
import numpy as np

RHO, C = 1.204, 343.2          # air at 20 deg C


def ts_driver(name, Fs, Re, Qes, Qms, Vas_L, Sd_cm2, Le, Xmax_mm, **extra):
    """Mechanical values derived from the measured small-signal set, so that the closed forms hold exactly."""
    sd = Sd_cm2 * 1e-4
    cms = Vas_L * 1e-3 / (RHO * C * C * sd * sd)
    ws = 2 * math.pi * Fs
    mms = 1 / (ws * ws * cms)
    return dict(extra, name=name, Fs=Fs, Re=Re, Qes=Qes, Qms=Qms, Qts=Qes * Qms / (Qes + Qms), Vas_L=Vas_L,
                Sd_cm2=Sd_cm2, Le=Le, Xmax_mm=Xmax_mm, Cms_mm_per_n=cms * 1e3, Mms_g=mms * 1e3,
                Rms=ws * mms / Qms, Bl=math.sqrt(ws * mms * Re / Qes))


# SB Acoustics SB23NRXS45-4, data sheet REV.1 30.04.2026 (datasheets/SB23NRXS45-4_sbacoustics.pdf).
# Data sheet's own derived values for comparison: Mms 27.2 g, Bl 6.9 Tm, Cms 1.33 mm/N, Rms 0.8 kg/s.
WOOFER = ts_driver('SB23NRXS45-4', Fs=27.0, Re=3.3, Qes=0.32, Qms=5.55, Vas_L=87.5, Sd_cm2=216.0, Le=0.29,
                   Xmax_mm=6.5, P_rated_W=60.0, sens_2v83_db=92.0)
# SB Acoustics SB23NBACS45-4 (aluminium cone, same frame and motor size), data sheet REV 04.05.2026
# (datasheets/SB23NBACS45-4_sbacoustics.pdf; owner's alternative, 2026-12-18). Sheet: Mms 32 g, Bl 6.7, Cms 1.45.
WOOFER_NBAC = ts_driver('SB23NBACS45-4', Fs=23.0, Re=3.3, Qes=0.35, Qms=5.4, Vas_L=95.0, Sd_cm2=216.0, Le=0.27,
                        Xmax_mm=6.5, P_rated_W=60.0, sens_2v83_db=90.0)
# SB23CACS45-4 (ceramic cone, the same motor and frame), data sheet REV.1 04.05.2026
# (datasheets/SB23CACS45-4_sbacoustics.pdf; owner's second alternative, 2026-12-18). Sheet: Mms 33 g, Bl 6.7, Cms 1.43.
WOOFER_CAC = ts_driver('SB23CACS45-4', Fs=23.0, Re=3.3, Qes=0.35, Qms=6.0, Vas_L=95.0, Sd_cm2=216.0, Le=0.27,
                       Xmax_mm=6.5, P_rated_W=60.0, sens_2v83_db=90.0)
# SB23MFCL45-4 (mineral-filled polypropylene cone, longer coil and motor), data sheet REV.5 04.05.2026
# (datasheets/SB23MFCL45-4_sbacoustics.pdf; the owner's woofer since 2026-12-27). Sheet: Mms 59 g, Bl 9.6, Cms 0.59.
WOOFER_MFCL = ts_driver('SB23MFCL45-4', Fs=27.0, Re=3.3, Qes=0.36, Qms=7.7, Vas_L=37.0, Sd_cm2=210.0, Le=0.73,
                        Xmax_mm=12.0, P_rated_W=150.0, sens_2v83_db=87.5)
WOOFERS = {'SB23MFCL45-4': WOOFER_MFCL, 'SB23NRXS45-4': WOOFER, 'SB23NBACS45-4': WOOFER_NBAC, 'SB23CACS45-4': WOOFER_CAC}


def _pr_mech(pr):
    """Passive radiator: mass, compliance and resistance in SI units, from data-sheet style values."""
    mmp, cmp_ = pr['mms_g'] * 1e-3, pr['cms_mm_per_n'] * 1e-3
    if pr.get('rms') is not None:
        rmp = pr['rms']
    else:
        rmp = math.sqrt(mmp / cmp_) / pr['qms']          # = 2 pi fp Mmp / Qmp
    return mmp, cmp_, rmp


def weighted(mms0_g, sd_cm2, cms_mm_per_n, qms0, added_g):
    """a radiator with added_g bolted on. Its Qms is published as supplied (mms0_g); the weight changes the mass, not the
    suspension's friction, so Rms stays and Q rises with sqrt(mass)"""
    rms = math.sqrt(mms0_g * 1e-3 / (cms_mm_per_n * 1e-3)) / qms0
    mms = mms0_g + added_g
    return dict(sd_cm2=sd_cm2, mms_g=mms, cms_mm_per_n=cms_mm_per_n, qms=qms0 * math.sqrt(mms / mms0_g), rms=rms)


def mass_for_port(vb_l, sp_cm2, fb):
    """Moving mass (kg) that makes a suspension-free radiator of area sp tune the box to fb: a port."""
    cab = vb_l * 1e-3 / (RHO * C * C)
    sp = sp_cm2 * 1e-4
    return sp * sp / ((2 * math.pi * fb) ** 2 * cab)


def box_tuning(vb_l, pr, n_pr):
    """Small's fb: the radiators' mass against box air and their own suspension in parallel."""
    cab = vb_l * 1e-3 / (RHO * C * C)
    mmp, cmp_, _ = _pr_mech(pr)
    sp = pr['sd_cm2'] * 1e-4
    map_, cap = mmp / (sp * sp) / n_pr, cmp_ * sp * sp * n_pr
    return 1 / (2 * math.pi * math.sqrt(map_ * cab * cap / (cab + cap)))


def simulate(drv, vb_l, pr, n_pr, f, ql=10.0, volts=2.83):
    """Response of the woofer in a box of vb_l litres with n_pr identical radiators (pr None or n_pr 0: sealed).

    Returns U (total radiated volume velocity, m3/s, complex), spl_half_db (1 m, half space), xd_mm and xp_mm (peak
    excursions for an rms drive of `volts`; each radiator), Z (input impedance, complex), fb (Hz).
    """
    f = np.asarray(f, dtype=float)
    w = 2 * np.pi * f
    s = 1j * w
    sd = drv['Sd_cm2'] * 1e-4
    cms, mms = drv['Cms_mm_per_n'] * 1e-3, drv['Mms_g'] * 1e-3
    zmd = s * mms + drv['Rms'] + 1 / (s * cms)
    # the voice coil: Re + s Le, or, given ze_k and ze_n (fitted to a measured impedance), Re + K (s / 6283)^n
    ze = drv['Re'] + (drv['ze_k'] * (s / 6283) ** drv['ze_n'] if 'ze_k' in drv else s * drv['Le'] * 1e-3)
    cab = vb_l * 1e-3 / (RHO * C * C)

    yb = s * cab                                         # box admittance seen by the cone's back (acoustic)
    if pr is not None and n_pr:
        mmp, cmp_, rmp = _pr_mech(pr)
        sp = pr['sd_cm2'] * 1e-4
        zmp = s * mmp + rmp + 1 / (s * cmp_)
        yb = yb + n_pr * sp * sp / zmp
        fb = box_tuning(vb_l, pr, n_pr)
    else:
        sp, zmp = 0.0, None
        fb = drv['Fs'] * math.sqrt(1 + drv['Vas_L'] / vb_l)
    if math.isfinite(ql):
        yb = yb + 2 * math.pi * fb * cab / ql            # leakage, Ql defined at the box's tuning

    zm_tot = zmd + sd * sd / yb                          # cone's mechanical load, box included
    i = volts / (ze + drv['Bl'] ** 2 / zm_tot)
    vd = drv['Bl'] * i / zm_tot
    pb = -sd * vd / yb                                   # box pressure: the cone moving out lowers it
    u = sd * vd * (s * cab) / yb                         # what leaves the box: cone + radiators + leak
    p = RHO * s * u / (2 * np.pi)                        # half space, 1 m
    out = dict(f=f, U=u, spl_half_db=20 * np.log10(np.abs(p) / 20e-6),       # volts rms -> p rms
               xd_mm=np.abs(vd / s) * math.sqrt(2) * 1e3, Z=volts / i, fb=fb)
    if zmp is not None:
        out['xp_mm'] = np.abs(sp * pb / zmp / s) * math.sqrt(2) * 1e3
    return out
