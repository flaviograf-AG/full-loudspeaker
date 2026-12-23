"""Tests for system.py: the whole speaker (woofer box, coax in the head, passive crossover).

Values calibrated by running the code first (system.fit on the published data), then asserted: 2026-12-18 with the
SICA 6.5 (Z004102), again 2026-12-19 with the owner's SICA 5.5 (Z002810), again 2026-12-23 with the manufacturers'
measured files (SB23CACS45-4, the owner's woofer; SICA's Z002810) and the woofer's compensation network.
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
def pick():
    """the owner's woofer (sy.PICK, SB23CACS45-4, from SB's measured files) and its fitted crossover"""
    drv = sy.drivers()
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


def test_bass_shape_leaves_out_the_voice_coil():
    """Nor may the coil's loss below 400 Hz raise the target (2026-12-23 review): the measured coil costs 0.99 dB at
    400 Hz against 60-120 Hz, and with it in, the target was flat from 40.5 Hz, where the box is 0.97 dB down. The box
    alone (the coil a plain resistance): -0.97 dB at 40 Hz, -0.21 dB at 100 Hz, under 1 up to 392 Hz."""
    nat = sy.woofer()['nat']
    at = lambda q: float(xo.db(nat[np.argmin(abs(F - q))]) - xo.db(np.ones(1))[0])
    assert at(40) == pytest.approx(-0.97, abs=0.05) and at(100) == pytest.approx(-0.21, abs=0.05)
    assert np.all(nat[F < 300] < 1.0)


def test_radiator_mass_comes_from_the_bass_study():
    """Two SB20PFCR-00 (76.7 g as supplied): +5 g each for the plan's woofer, +35 g for the other two."""
    assert sy.pr_choice(bp.WOOFERS['SB23NRXS45-4'])['mms_g'] == pytest.approx(81.7)
    assert sy.pr_choice(bp.WOOFERS['SB23NBACS45-4'])['mms_g'] == pytest.approx(111.7)
    assert sy.pr_choice(bp.WOOFERS['SB23CACS45-4'])['mms_g'] == pytest.approx(111.7)


def test_fit_meets_the_targets(pick):
    """2026-12-23 (measured files, compensation network, level never above the woofer's own, judged from 30 Hz, the
    target the box's own roll-off without the voice coil): level 85.46 dB (the woofer's own 85.64), window rms 0.72 dB,
    worst 2.00 dB, load 2.98 ohm at 27 Hz. (With the coil in the target, the first refit: 84.51, 0.72, 1.97, 2.95.)
    Before, on the T/S model of the SB23NBACS45-4 and SICA's traced 5.5: 85.95, 0.87, 2.04, 2.69 (6.5: 86.3, 1.00, 2.36,
    2.67), the level 2.2 dB above the woofer's own: what the owner saw as the woofer and the speaker not matching
    (2026-12-19)."""
    drv, best = pick
    sm = sy.summary(best, drv)
    assert best['pol'] == (1, -1, -1)
    assert best['level'] == pytest.approx(85.46, abs=0.2)
    assert best['level'] <= sy.default_level(drv) + 1e-9        # 85.64 dB: never above the woofer's own level
    assert sm['window_rms_db'] <= 0.8
    assert sm['window_dev_db'] <= 2.1
    assert sm['z_min_ohm'] >= 2.85
    r = sm['r']
    lv = [xo.db(sy.pw_mean([r[a]['each'][k] for a in sy.WINDOW])) for k in range(3)]
    m = (F > 120) & (F < 400)
    cross = F[m][np.argmin(np.abs(lv[0][m] - lv[1][m]))]
    assert cross == pytest.approx(220, rel=0.05)
    # the tweeter is never louder than the mid below SICA's 3 kHz minimum, except within a third of an octave of it
    below = (F > 800) & (F < 3000 * 2 ** (-1 / 3))
    assert np.all(lv[2][below] < lv[1][below])


def test_the_mid_must_be_reversed(pick):
    """With 12 dB/oct slopes at 220 Hz the woofer and mid arrive about 120 degrees apart: wired alike they cancel
    (the fault found 2026-12-18). With the 5.5, reversed: 85.2-86.1 dB at 150-300 Hz; wired alike: at most 76.5 dB
    (the 6.5: 85.5-86.5 and 76.0); 8.77 dB apart, bound 8.5.
    The head revision (2026-12-22) shrinks the bubble from 14.14 L to the head as built, 6.0 L: reversed 85.18-86.13 dB,
    wired alike at most 76.73 dB, 8.45 dB apart. The bubble explains it: the same fit with BUBBLE_L 14.138 gives back
    85.23-86.09, 76.45 and 8.77. The bound moves with it and keeps about the original's room under its calibration
    (8.5 was 0.27 dB under 8.77): 8.2, 0.25 dB under 8.45.
    Refitted 2026-12-23 (the owner's woofer from SB's measured files, the compensation network, the target without the
    voice coil): reversed 84.86-85.84 dB, wired alike at most 76.08, 8.78 dB apart (bound 8.5, the same room)."""
    drv, best = pick
    band = (F > 150) & (F < 300)
    good = window(sy.run(best['x'], drv, None, (1, -1, -1), angles=sy.WINDOW))[band]
    bad = window(sy.run(best['x'], drv, None, (1, 1, -1), angles=sy.WINDOW))[band]
    assert good.max() - good.min() < 1.5
    assert good.min() - bad.max() > 8.5


# ---- the owner's woofer and its bass (2026-12-23: "Response curves of woofer dont match response curve of overall
# loudspeaker", 2026-12-19). Cause: the low-pass coil resonated with the cone's moving mass (Mms / Bl^2) near 80 Hz.
def test_the_bass_follows_the_woofer(pick):
    """The speaker's listening-window sum against the box's own bass roll-off (system.woofer: nat) at the system's level:
    within 1 dB from 30 to 300 Hz (-0.73 dB at 33 Hz to +0.49 dB; 20-30 Hz: -0.44 to +0.89). Before the fix: 2.4 dB
    short at 40 Hz, -3 dB at 44 Hz instead of 32 Hz."""
    drv, best = pick
    r = sy.summary(best, drv)['r']
    dev = window(r) - best['level'] - (xo.db(drv['w']['nat']) - xo.db(np.ones(1))[0])
    m = (F >= 30) & (F <= 300)
    assert np.abs(dev[m]).max() <= 1.0
    assert np.abs(dev[m]).max() == pytest.approx(0.73, abs=0.05)


def test_no_filter_lifts_the_woofer_above_the_box_tuning(pick):
    """The woofer's filter (voltage on its terminals over the amplifier's) rises at most 0.06 dB over 0 from 30 to 150 Hz.
    Below 30 Hz, under the box's tuning, it lifts the woofer by 0.65 dB at 23 Hz. There the cone unloads and its travel
    climbs fast (3.1 mm per 2.83 V at 23 Hz, 0.9 mm at the tuning), so the lift is allowed only because forbidding it costs more
    (system.fit; plan rulings, 2026-12-23) and the loudest sine before the cone's limit does not depend on the filter."""
    drv, best = pick
    h, _ = sy.transfers(best['x'], drv)
    g = 20 * np.log10(np.abs(h[0]))
    assert g[(F >= 30) & (F <= 150)].max() <= 0.1
    assert g[F < 30].max() == pytest.approx(0.65, abs=0.1)


def test_the_compensation_network_is_what_stops_the_lift(pick):
    """The same parts without the R-L-C across the woofer (its capacitor opened, not refitted): the filter lifts the
    woofer by 3.65 dB at 70 Hz, the coil and the cone's moving mass (Mms / Bl^2 = 734 uF on the sheet's values) in
    resonance."""
    drv, best = pick
    x = best['x'].copy()
    x[sy.NAMES.index('Cz uF')] = 1e-6
    h, _ = sy.transfers(x, drv)
    g = 20 * np.log10(np.abs(h[0]))
    s = (F >= 50) & (F <= 120)
    assert g[s].max() == pytest.approx(3.65, abs=0.2) and F[s][np.argmax(g[s])] == pytest.approx(70, rel=0.05)
    w = bp.WOOFERS[sy.PICK]
    assert w['Mms_g'] * 1e-3 / w['Bl'] ** 2 * 1e6 == pytest.approx(734, abs=5)


def test_travel_limits_do_not_depend_on_the_level(pick):
    """Below the crossover the cone's travel per dB is set by its area, the box and the radiators: a level correction
    may move a power limit, never a travel limit (2026-12-23 review). The aluminium and ceramic woofers (same cone area
    and Xmax, levels 1.8 dB apart) reach the same travel limits; and the speaker's woofer-travel limit at 40 Hz is the
    bass study's half-space one (100.6 dB) less the box front's baffle step (5.9 dB): 94.7 dB."""
    import bass_options as bo, sound_design as sd
    prs = {p['model']: p for p in bo.radiators()}
    caps = {}
    for wn in ('SB23NBACS45-4', 'SB23CACS45-4'):
        added, e = bo.best_tuning(prs['SB20PFCR-00'], bp.WOOFERS[wn])
        b = dict(woofer=wn, pr='SB20PFCR-00', added=added, e=e)
        caps[wn] = (sd.bass_max(b, prs['SB20PFCR-00']), b)
    (m_a, lim_a), _ = caps['SB23NBACS45-4']
    (m_c, lim_c), b_c = caps['SB23CACS45-4']
    travel = np.char.endswith(lim_a.astype(str), 'travel') & np.char.endswith(lim_c.astype(str), 'travel')
    assert travel.sum() > 100 and np.abs(m_a - m_c)[travel].max() < 0.01
    half40 = float(np.interp(40.0, bo.F, m_c))
    drv, best = pick
    lim = sd.limits(drv, best, drv['w']['sim'])
    key = [k for k in lim if k.startswith('woofer travel')][0]
    i = np.argmin(abs(F - 40))
    got = window(sy.summary(best, drv)['r'])[i] + 20 * np.log10(lim[key][i] / 2.83)
    step = 20 * np.log10(np.abs(sy.baffle_step(sy.WIDTH_M)[i]))
    assert half40 == pytest.approx(100.6, abs=0.1) and got == pytest.approx(half40 + step, abs=0.15)


def test_the_measured_unit_was_new():
    """SB's impedance file fitted (Re + one resonance + K (jw/6283)^n, complex): Re 3.65 ohm, Fs 33.6 Hz, Qms 8.06,
    Qes 0.60, K 2.50, n 0.77 at 1.0 % rms. The sheet's broken-in values: 3.3 ohm, 23 Hz, 6.0, 0.35. Only K and n are
    used (sb23cacs45_4/SOURCES.md)."""
    c = sy.sb_coil()
    assert c['Re'] == pytest.approx(3.65, abs=0.02) and c['fs'] == pytest.approx(33.6, abs=0.1)
    assert c['Qms'] == pytest.approx(8.06, abs=0.05) and c['Qes'] == pytest.approx(0.598, abs=0.005)
    assert c['K'] == pytest.approx(2.50, abs=0.02) and c['n'] == pytest.approx(0.769, abs=0.005) and c['rms_pct'] < 1.1
    w = sy.woofer()['drv']
    assert w['Re'] == 3.3 and w['ze_k'] == c['K'] and w['ze_n'] == c['n']


def test_the_woofer_is_sbs_measurement_above_and_the_model_below():
    """merged_response: SB's measured response from 700 Hz up (within 0.04 dB), below 380 Hz the T/S model (with the
    measured voice coil) 0.61 dB louder than it reads, to meet SB's level at 400-700 Hz (within 0.15 dB)."""
    w = sy.woofer()
    assert w['model_shift_db'] == pytest.approx(0.61, abs=0.02)
    f_m, db_m, _ = xo.read_curve(sy.SB_FRD)
    a = (F >= 700) & (F <= 15000)
    assert np.abs(xo.db(w['half'])[a] - np.interp(np.log10(F[a]), np.log10(f_m), db_m)).max() < 0.05
    b = (F >= 20) & (F <= 380)
    model = xo.db(bp.RHO * sy.S * w['sim']['U'] / (2 * np.pi)) + w['model_shift_db']
    assert np.abs(xo.db(w['half'])[b] - model[b]).max() < 0.15


def test_aluminium_and_ceramic_behave_alike_below_the_crossover():
    """Same motor, Fs, Vas and Qes on SB's sheets: the same bass shape, within 0.19 dB from 20 to 100 Hz. Their levels
    differ by 1.78 dB since 2026-12-23: the aluminium's T/S model (voice coil Re + s Le) is set to its sheet's 90 dB at
    400 Hz; the ceramic's (voice coil from SB's measured impedance, which costs 1.3 dB more at 400 Hz than Le does) is
    set to SB's measured response at 400-700 Hz. Le understates the coil's losses at 400 Hz, so a T/S model set to the
    sheet there puts its bass too low: the "1.2-1.3 dB high" of bass_pr's tests. (Both from T/S: within 0.1 dB.)"""
    a = sy.woofer(bp.WOOFERS['SB23NBACS45-4'])['p']
    c = sy.woofer(bp.WOOFERS['SB23CACS45-4'])['p']
    d = xo.db(c) - xo.db(a)
    b = (F > 20) & (F < 100)
    assert d[b].mean() == pytest.approx(1.78, abs=0.05) and np.abs(d[b] - d[b].mean()).max() < 0.25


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
    second-order high-pass; 7.2 in the 14.1 L bubble; the 6.5: 8.3 dB). The voice coil's own loss adds damping in the
    model, hence the margin: 0.45 dB with the coil fitted to the traced impedance (7.97 dB), 0.53 dB to SICA's measured one
    (2026-12-23: 8.05 dB; K 4.48, n 0.64 against 4.15, 0.67, 0.6 ohm at 43 Hz against 0.5)."""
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
    assert below == pytest.approx(20 * np.log10(abs(hp(0.5j)) / abs(hp(1j))), abs=0.6)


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
    """The head revision (2026-12-22) shrinks the bubble from 14.138 L (the head of 2026-12-19) to the head as built (the
    revision did not refit the crossover, design 2026-12-22, Not goals; it was refitted on 2026-12-23): the mid's level on
    axis at the 220 Hz crossover moves by less than 0.5 dB. The value is reported in the design's §1 (pre-flight ruling G:
    no file written here)."""
    at_220 = lambda: float(np.interp(220.0, F, np.abs(sy.mid()['p']['0'])))
    built = sy.BUBBLE_L
    now = at_220()
    monkeypatch.setattr(sy, 'BUBBLE_L', 14.138)
    change = 20 * np.log10(now / at_220())
    assert abs(change) < 0.5, 'the mid at 220 Hz moves %+.3f dB from 14.138 L to %.3f L' % (change, built)
