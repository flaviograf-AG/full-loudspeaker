"""Tests for system.py: the whole speaker (woofer box, coax in the head, passive crossover).

Values calibrated by running the code first (system.fit on the published data), then asserted: 2026-12-18 with the
SICA 6.5 (Z004102), again 2026-12-19 with the owner's SICA 5.5 (Z002810).
"""
import os, sys
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bass_pr as bp
import system as sy
import xover as xo

F = sy.F


@pytest.fixture(scope='module')
def nbac():
    drv = sy.drivers(bp.WOOFERS['SB23NBACS45-4'])
    return drv, sy.fit(drv)


def window(r):
    return xo.db(sy.pw_mean([r[a]['p'] for a in sy.WINDOW]))


def test_bass_shape_ends_at_400_hz():
    """The flat target follows the box's own bass roll-off only: the woofer's treble roll-off (its voice coil's
    inductance, 10 dB from 400 Hz to 8 kHz) must not lower the target there (the fault found 2026-12-18)."""
    drv = sy.drivers(bp.WOOFERS['SB23NBACS45-4'])
    assert np.all(drv['w']['nat'][F >= 400] == 1.0)
    assert np.all(drv['w']['nat'] <= 1.0)
    i400, i8k = np.argmin(abs(F - 400)), np.argmin(abs(F - 8000))
    assert xo.db(drv['w']['p'])[i8k] - xo.db(drv['w']['p'])[i400] == pytest.approx(-10.3, abs=0.3)


def test_radiator_mass_comes_from_the_bass_study():
    """Two SB20PFCR-00 (76.7 g as supplied): +5 g each for the plan's woofer, +35 g for the other two."""
    assert sy.pr_choice(bp.WOOFERS['SB23NRXS45-4'])['mms_g'] == pytest.approx(81.7)
    assert sy.pr_choice(bp.WOOFERS['SB23NBACS45-4'])['mms_g'] == pytest.approx(111.7)
    assert sy.pr_choice(bp.WOOFERS['SB23CACS45-4'])['mms_g'] == pytest.approx(111.7)


def test_fit_meets_the_targets(nbac):
    drv, best = nbac
    sm = sy.summary(best, drv)
    assert best['pol'] == (1, -1, -1)
    assert best['level'] == pytest.approx(86.0, abs=0.2)       # 5.5: 85.95 dB (6.5: 86.3)
    assert sm['window_rms_db'] <= 0.95                         # 5.5: 0.87 dB (6.5: 1.00)
    assert sm['window_dev_db'] <= 2.2                          # 5.5: 2.04 dB (6.5: 2.36)
    assert sm['z_min_ohm'] >= 2.6                              # 5.5: 2.69 ohm (6.5: 2.67)
    r = sm['r']
    lv = [xo.db(sy.pw_mean([r[a]['each'][k] for a in sy.WINDOW])) for k in range(3)]
    m = (F > 120) & (F < 400)
    cross = F[m][np.argmin(np.abs(lv[0][m] - lv[1][m]))]
    assert cross == pytest.approx(220, rel=0.05)
    # the tweeter is never louder than the mid below SICA's 3 kHz minimum, except within a third of an octave of it
    below = (F > 800) & (F < 3000 * 2 ** (-1 / 3))
    assert np.all(lv[2][below] < lv[1][below])


def test_the_mid_must_be_reversed(nbac):
    """With 12 dB/oct slopes at 220 Hz the woofer and mid arrive about 120 degrees apart: wired alike they cancel
    (the fault found 2026-12-18). With the 5.5, reversed: 85.2-86.1 dB at 150-300 Hz; wired alike: at most 76.5 dB
    (the 6.5: 85.5-86.5 and 76.0); 8.77 dB apart, bound 8.5.
    The head revision (2026-12-22) shrinks the bubble from 14.14 L to the head as built, 6.0 L: reversed 85.18-86.13 dB,
    wired alike at most 76.73 dB, 8.45 dB apart. The bubble explains it: the same fit with BUBBLE_L 14.138 gives back
    85.23-86.09, 76.45 and 8.77. The bound moves with it and keeps about the original's room under its calibration
    (8.5 was 0.27 dB under 8.77): 8.2, 0.25 dB under 8.45. The crossover's parts in the design are not refitted (design
    2026-12-22, Not goals)."""
    drv, best = nbac
    band = (F > 150) & (F < 300)
    good = window(sy.run(best['x'], drv, None, (1, -1, -1), angles=sy.WINDOW))[band]
    bad = window(sy.run(best['x'], drv, None, (1, 1, -1), angles=sy.WINDOW))[band]
    assert good.max() - good.min() < 1.5
    assert good.min() - bad.max() > 8.2


def test_aluminium_and_ceramic_behave_alike_below_the_crossover():
    """Same motor, Fs, Vas and Qes on SB's sheets: their woofer outputs agree within 0.1 dB from 20 to 300 Hz."""
    a = sy.woofer(bp.WOOFERS['SB23NBACS45-4'])['p']
    c = sy.woofer(bp.WOOFERS['SB23CACS45-4'])['p']
    m = (F > 20) & (F < 300)
    assert np.abs(xo.db(a)[m] - xo.db(c)[m]).max() < 0.1


# ---- the coax: SICA 5.5 C 1.5 CP (Z002810), the owner's choice of 2026-12-19
def test_the_coax_is_the_5_5():
    c = sy.COAXES[sy.COAX]
    assert sy.COAX == 'Z002810'
    assert 1 / (2 * np.pi * np.sqrt(c['Mms'] * c['Cms'])) == pytest.approx(62.0, abs=0.3)      # the sheet's own fs
    assert 2 * np.pi * c['fs'] * c['Mms'] * c['Re'] / c['Bl'] ** 2 == pytest.approx(0.34, abs=0.01)   # the sheet's Qes


def test_the_mid_in_the_bubble_is_a_damped_closed_box():
    """In the bubble the 5.5 becomes a closed box: fc = fs sqrt(1 + Vas / V), Qtc = Qts sqrt(1 + Vas / V) = 0.43 with V
    the head as built (BUBBLE_L, 6.0 L: fc 85.6 Hz; 0.36 in the 14.1 L bubble of 2026-12-19). Its impedance peaks at fc
    at Re + Bl^2 / Rms (75.5 ohm; the 6.5: 80.8), and an octave below fc its cone gives 7.5 dB less than at fc (ideal
    second-order high-pass; 7.2 in the 14.1 L bubble; the 6.5: 8.3 dB). The voice coil's own loss adds up to 0.45 dB of
    damping in the model, hence the margin."""
    c = sy.COAXES['Z002810']
    vas = 1.204 * 343.2 ** 2 * c['Sd'] ** 2 * c['Cms'] * 1e3
    a = 1 + vas / sy.BUBBLE_L
    fc, qtc = c['fs'] * np.sqrt(a), 0.31 * np.sqrt(a)
    m = sy.mid()
    z = np.abs(m['z']); band = (F > 30) & (F < 200); i = np.argmax(np.where(band, z, 0))
    assert F[i] == pytest.approx(fc, rel=0.015)
    assert z[i] == pytest.approx(c['Re'] + c['Bl'] ** 2 / c['Rms'], rel=0.02)
    out = np.abs(sy.W * m['u'])
    below = 20 * np.log10(np.interp(fc / 2, F, out) / np.interp(fc, F, out))
    hp = lambda s: s * s / (s * s + s / qtc + 1)
    assert below == pytest.approx(20 * np.log10(abs(hp(0.5j)) / abs(hp(1j))), abs=0.5)


def test_the_smaller_cone_spreads_wider_at_the_tweeter_crossover():
    """The head's BEM was run with the 6.5's cone: the mid's spread is moved to the 5.5's by the ratio of two flat
    pistons (radii 50.0 and 62.5 mm): at 3 kHz, 50 degrees off axis, 3.7 dB more; on axis nothing."""
    i = np.argmin(abs(F - 3000))
    assert 20 * np.log10(sy.cone_spread('Z002810', '50')[i]) == pytest.approx(3.7, abs=0.3)
    assert np.allclose(sy.cone_spread('Z002810', '0'), 1.0)
    assert np.allclose(sy.cone_spread('Z004102', '50'), 1.0)


def test_timing_matches_the_head_as_built():
    # the woofer's acoustic centre behind the coax's comes from the head's layout (head/layout.py), not a copy:
    # 2.817 mm with the SICA 5.5 at its 23-degree cone (2026-12-19; the 6.5 head gave 4.68)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'head'))
    import layout
    assert sy.WOOFER_BEHIND_M == pytest.approx(layout.acoustic_offset_mm() / 1000.0, abs=1e-6)


def test_bubble_matches_the_head_as_built():
    # the coax's sealed air is the closed head's net air from its build report (head/closed_head_report.json), not a copy:
    # 14.14 L with the SICA 5.5 at 23 deg (2026-12-19); the head revision's 0.75 teardrop, 5.9 L (design 2026-12-22, §1)
    import json
    rep = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'head', 'closed_head_report.json')
    net = json.load(open(rep, encoding='utf-8'))['bubble']['net_l']
    assert sy.BUBBLE_L == pytest.approx(net, abs=1e-9)
    assert net == pytest.approx(5.9, abs=0.3)


def test_bubble_change_at_220_hz_is_small(monkeypatch):
    """The head revision (2026-12-22) shrinks the bubble from 14.138 L (the head of 2026-12-19) to the head as built, and the
    crossover's parts are not refitted (design 2026-12-22, Not goals): the mid's level on axis at the 220 Hz crossover moves by
    less than 0.5 dB. The value is reported in the design's §1 (pre-flight ruling G: no file written here)."""
    at_220 = lambda: float(np.interp(220.0, F, np.abs(sy.mid()['p']['0'])))
    built = sy.BUBBLE_L
    now = at_220()
    monkeypatch.setattr(sy, 'BUBBLE_L', 14.138)
    change = 20 * np.log10(now / at_220())
    assert abs(change) < 0.5, 'the mid at 220 Hz moves %+.3f dB from 14.138 L to %.3f L' % (change, built)
