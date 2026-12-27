"""Tests for system.py: the whole speaker (woofer box, coax in the head, passive crossover).

Values calibrated by running the code first (system.fit on the published data), then asserted: 2026-12-19 with the
owner's SICA 5.5 (Z002810), again 2026-12-23 with the manufacturers' measured files (SB23CACS45-4, the owner's woofer;
SICA's Z002810) and the woofer's compensation network, and again 2026-12-24: the coax's off axis from SICA's polar plots
(the printed head's own diffraction no longer modelled), 14 parts (R3 gone, option A), the mid-tweeter crossing held at
3 kHz or above (system.XO_MIN_HZ). The limits (sound_design.limits) again 2026-12-26: SICA's 120 W for the whole coax,
shared by its sections, and the speaker's stated rating (60 W into 4 ohm) as the cap, the owner's amplifier beside it;
later that day the 60 W renamed the ceiling for test tones and sweeps (the power rating is parts_round's pink-noise one).
Again 2026-12-27: the SB23MFCL45-4 with one resistor in series in place of the compensation network (12 parts), and the
woofers' levels from the plain Le (merged_response).
"""
import math, os, sys
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bass_pr as bp
import system as sy
import xover as xo

F = sy.F


@pytest.fixture(scope='module')
def pick():
    """the owner's woofer (sy.PICK, SB23MFCL45-4, from SB's sheet) and its fitted crossover"""
    drv = sy.drivers()
    return drv, sy.fit(drv)


def window(r):
    return xo.db(sy.pw_mean([r[a]['p'] for a in sy.WINDOW]))


def test_bass_shape_ends_at_400_hz():
    """The flat target follows the box's own bass roll-off only: the woofer's treble roll-off (its voice coil's
    inductance, 10 dB from 400 Hz to 8 kHz) must not lower the target there (the fault found 2026-12-18). With the box's
    simulated step in place of the one-pole one (crossover refit of 2026-12-25) the woofer falls 11.1 dB from 400 Hz to
    8 kHz (10.3 before): the simulated step is 1.9 dB higher at 400 Hz, 1.1 dB at 8 kHz."""
    drv = sy.drivers(bp.WOOFERS['SB23NBACS45-4'])
    assert np.all(drv['w']['nat'][F >= 400] == 1.0)
    assert np.all(drv['w']['nat'] <= 1.0)
    i400, i8k = np.argmin(abs(F - 400)), np.argmin(abs(F - 8000))
    assert xo.db(drv['w']['p'])[i8k] - xo.db(drv['w']['p'])[i400] == pytest.approx(-11.1, abs=0.3)


def test_bass_shape_leaves_out_the_voice_coil():
    """Nor may the coil's loss below 400 Hz raise the target (2026-12-23 review): the box alone (the coil a plain
    resistance): -1.25 dB at 40 Hz, -0.78 dB at 100 Hz, under 1 all the way to 300 Hz (the SB23CACS45-4: -0.97, -0.21)."""
    nat = sy.woofer()['nat']
    at = lambda q: float(xo.db(nat[np.argmin(abs(F - q))]) - xo.db(np.ones(1))[0])
    assert at(40) == pytest.approx(-1.25, abs=0.05) and at(100) == pytest.approx(-0.78, abs=0.05)
    assert np.all(nat[F < 300] < 1.0)


def test_radiator_mass_comes_from_the_bass_study():
    """Two SB20PFCR-00 (76.7 g as supplied): +10 g each for the plan's woofer, +35 g for the
    aluminium and ceramic ones; the SB23MFCL45-4's 35 g is set (system.PR_ADDED_G; owner 2026-12-27: "keep the sb radiators")."""
    assert sy.pr_choice(bp.WOOFERS['SB23MFCL45-4'])['mms_g'] == pytest.approx(111.7) and sy.PICK == 'SB23MFCL45-4'
    assert sy.pr_choice(bp.WOOFERS['SB23NRXS45-4'])['mms_g'] == pytest.approx(86.7)
    assert sy.pr_choice(bp.WOOFERS['SB23NBACS45-4'])['mms_g'] == pytest.approx(111.7)
    assert sy.pr_choice(bp.WOOFERS['SB23CACS45-4'])['mms_g'] == pytest.approx(111.7)


def test_fit_meets_the_targets(pick):
    """2026-12-27 (SB23MFCL45-4, 31.4 mm behind the coax, Rw in series): level 82.60 dB, the woofer's own (never above
    it), window rms 0.79 dB, worst 1.90 dB, load 3.27 ohm at 72 Hz, crossings 222 Hz and 3129 Hz. (2026-12-25, the
    SB23CACS45-4 with the compensation network: 84.71 dB, 0.77, 2.19, 3.00 ohm, 222 and 3173 Hz; the earlier fits: git.)"""
    drv, best = pick
    sm = sy.summary(best, drv)
    assert best['pol'] == (1, -1, -1)
    assert len(best['x']) == len(sy.NAMES) == 12
    assert best['level'] == pytest.approx(82.60, abs=0.2)
    assert best['level'] <= sy.default_level(drv) + 1e-9
    assert sm['window_rms_db'] == pytest.approx(0.79, abs=0.03)
    assert sm['window_dev_db'] == pytest.approx(1.90, abs=0.1)
    assert sm['z_min_ohm'] == pytest.approx(3.27, abs=0.03)
    r = sm['r']
    lv = [xo.db(sy.pw_mean([r[a]['each'][k] for a in sy.WINDOW])) for k in range(3)]
    m = (F > 120) & (F < 400)
    cross = F[m][np.argmin(np.abs(lv[0][m] - lv[1][m]))]
    assert cross == pytest.approx(220, rel=0.05)
    # the tweeter is under the mid all the way to SICA's 3 kHz minimum (owner, 2026-12-24), and they cross above it
    below = (F > 800) & (F < sy.XO_MIN_HZ)
    assert np.all(lv[2][below] < lv[1][below] - sy.XO_MARGIN_DB)
    m = (F > 2000) & (F < 5000)
    hi = F[m][np.argmin(np.abs(lv[1][m] - lv[2][m]))]
    assert sy.XO_MIN_HZ <= hi == pytest.approx(3129, rel=0.02)


def test_the_mid_must_be_reversed(pick):
    """With 12 dB/oct slopes at 220 Hz the woofer and mid arrive about 120 degrees apart: wired alike they cancel
    (the fault found 2026-12-18). At 150-300 Hz (2026-12-27, the SB23MFCL45-4 31.4 mm behind the coax): reversed
    81.58-82.93 dB, wired alike at most 76.38, 5.20 dB apart; bound 5.2. (The SB23CACS45-4 at 1.55 mm: 8.09 apart.)"""
    drv, best = pick
    band = (F > 150) & (F < 300)
    good = window(sy.run(best['x'], drv, None, (1, -1, -1), angles=sy.WINDOW))[band]
    bad = window(sy.run(best['x'], drv, None, (1, 1, -1), angles=sy.WINDOW))[band]
    assert good.max() - good.min() < 1.5
    assert good.min() - bad.max() > 5.2


# ---- the owner's woofer and its bass (2026-12-23: "Response curves of woofer dont match response curve of overall
# loudspeaker", 2026-12-19). Cause: the low-pass coil resonated with the cone's moving mass (Mms / Bl^2) near 80 Hz.
def test_the_bass_follows_the_woofer(pick):
    """The speaker's listening-window sum against the box's own bass roll-off (system.woofer: nat) at the system's level,
    30 to 300 Hz: -2.72 dB at 30 Hz to +1.18 dB at 53 Hz (2026-12-27). That is the price of one series resistor in place
    of the compensation network (within 0.40 dB with it, for about EUR 68 more a speaker); the owner chose the resistor."""
    drv, best = pick
    r = sy.summary(best, drv)['r']
    dev = window(r) - best['level'] - (xo.db(drv['w']['nat']) - xo.db(np.ones(1))[0])
    m = (F >= 30) & (F <= 300)
    assert dev[m].min() == pytest.approx(-2.72, abs=0.05) and dev[m].max() == pytest.approx(1.18, abs=0.1)


def test_the_filter_barely_lifts_the_woofer(pick):
    """The woofer's filter (voltage on its terminals over the amplifier's) lifts it by at most 1.09 dB, at 51 Hz, from 30
    to 150 Hz, and not at all below 30 Hz (-0.30 dB at most), where the cone unloads and its travel climbs fast."""
    drv, best = pick
    h, _ = sy.transfers(best['x'], drv)
    g = 20 * np.log10(np.abs(h[0]))
    assert g[(F >= 30) & (F <= 150)].max() == pytest.approx(1.09, abs=0.1)
    assert g[F < 30].max() < 0.0


def test_the_series_resistor_is_what_stops_the_lift(pick):
    """The same parts with Rw shorted (not refitted): the filter lifts the woofer by 4.60 dB at 68 Hz, the coil and the
    cone's moving mass (Mms / Bl^2 = 643 uF on the sheet's values) in resonance; with it 1.09 dB."""
    drv, best = pick
    x = np.array(best['x'], dtype=float)
    x[sy.NAMES.index('Rw ohm')] = 1e-6
    h, _ = sy.transfers(x, drv)
    g = 20 * np.log10(np.abs(h[0]))
    s = (F >= 50) & (F <= 120)
    assert g[s].max() == pytest.approx(4.60, abs=0.1) and F[s][np.argmax(g[s])] == pytest.approx(68, rel=0.05)
    w = bp.WOOFERS[sy.PICK]
    assert w['Mms_g'] * 1e-3 / w['Bl'] ** 2 * 1e6 == pytest.approx(643, abs=5)
    assert w['Mms_g'] == pytest.approx(59, abs=0.5) and w['Bl'] == pytest.approx(9.6, abs=0.1)         # the sheet's own


def test_travel_limits_do_not_depend_on_the_level(pick):
    """Below the crossover the cone's travel per dB is set by its area, the box and the radiators: a level correction
    may move a power limit, never a travel limit (2026-12-23 review). The aluminium and ceramic woofers (same cone area
    and Xmax, different levels) reach the same travel limits; and the speaker's woofer-travel limit at 40 Hz is the bass
    study's half-space one (SB23MFCL45-4: 105.7 dB; the ceramic 100.6) less the box's step, 5.7 dB from the
    boundary-element run (system.box_step): 100.1 dB (the ceramic 94.9)."""
    import bass_options as bo, sound_design as sd
    prs = {p['model']: p for p in bo.radiators()}
    caps = {}
    for wn in ('SB23NBACS45-4', 'SB23CACS45-4'):
        added, e = bo.best_tuning(prs['SB20PFCR-00'], bp.WOOFERS[wn])
        b = dict(woofer=wn, pr='SB20PFCR-00', added=added, e=e)
        caps[wn] = (sd.bass_max(b, prs['SB20PFCR-00']), b)
    (m_a, lim_a), _ = caps['SB23NBACS45-4']
    (m_c, lim_c), _ = caps['SB23CACS45-4']
    travel = np.char.endswith(lim_a.astype(str), 'travel') & np.char.endswith(lim_c.astype(str), 'travel')
    assert travel.sum() > 100 and np.abs(m_a - m_c)[travel].max() < 0.01
    drv, best = pick
    e = bo.evaluate(prs['SB20PFCR-00'], sy.PR_ADDED_G[sy.PICK], bp.WOOFERS[sy.PICK])['r']
    half40 = float(np.interp(40.0, bo.F, e['spl_half_db'] + 20 * np.log10(bp.WOOFERS[sy.PICK]['Xmax_mm'] / e['xd_mm'])))
    lim = sd.limits(drv, best, drv['w']['sim'])
    key = [k for k in lim if k.startswith('woofer travel')][0]
    i = np.argmin(abs(F - 40))
    got = window(sy.summary(best, drv)['r'])[i] + 20 * np.log10(lim[key][i] / 2.83)
    step = 20 * np.log10(np.abs(sy.box_step()[i]))
    assert half40 == pytest.approx(105.7, abs=0.1) and got == pytest.approx(half40 + step, abs=0.2)


def test_sicas_120_w_is_shared_by_the_coax_sections():
    """SICA's 120 W AES is for the whole coax, cone and tweeter together (owner, 2026-12-26): one test voltage,
    sqrt(120 W x the rated Zmin, 6.45 ohm) = 27.8 V rms. SICA states no split and no test band: the model's estimate,
    pink noise 20 Hz-20 kHz through SICA's minimum filter (2nd-order Butterworth at 3.0 kHz for the tweeter, the cone
    behind the matching low-pass), gives the cone 0.725 of the power (23.7 V rms on its terminals, 1.4 dB under the
    whole 27.8 V) and the tweeter 0.275 (14.6 V); the two add to 1. The tweeter's share is also the closed form
    ln((1 + (20k/3k)^4) / (1 + (20/3k)^4)) / (4 ln 1000)."""
    import sound_design as sd
    assert sd.RATED_W['coax'] == 120.0 and sd.AES_BAND_HZ == (20.0, 20000.0) and sd.AES_SPLIT_HZ == sy.XO_MIN_HZ == 3000.0
    sh = sd.aes_shares()
    assert sh['mid'] == pytest.approx(0.725, abs=0.001) and sh['tweeter'] == pytest.approx(0.275, abs=0.001)
    assert sh['mid'] + sh['tweeter'] == pytest.approx(1.0, abs=1e-9)
    closed = math.log((1 + (20000 / 3000) ** 4) / (1 + (20 / 3000) ** 4)) / (4 * math.log(1000))
    assert sh['tweeter'] == pytest.approx(closed, abs=1e-5)
    c = sd.coax_volts()
    assert c['zmin_ohm'] == pytest.approx(6.45, abs=0.005) and c['test_v'] == pytest.approx(27.8, abs=0.05)
    assert c['mid_v'] == pytest.approx(23.7, abs=0.05) and c['tweeter_v'] == pytest.approx(14.6, abs=0.05)
    assert 20 * math.log10(c['mid_v'] / c['test_v']) == pytest.approx(-1.39, abs=0.01)


def test_the_test_tone_ceiling_caps_and_the_amplifiers_current_does_not_bind(pick):
    """The ceiling for test tones and sweeps (owner, 2026-12-26: "I don't listen loud, so we can indicate a power limit
    of our choosing"), a 60 W sine into 4 ohm, 15.49 V rms at the amplifier, is the cap in limits(), flat at that
    voltage. The owner's amplifier (Audiophonics LPA-S400ET: 425 W into 4 ohm at 1 % THD, 41.2 V rms; 450 W into 2 ohm,
    so 15 A) stays on record and can still be the cap (cap=sd.AMP_CAP). Its current does not bind: it holds full voltage down to
    41.2 / 15 = 2.75 ohm, under the speaker's lowest 3.27 ohm (12.6 A there at full voltage)."""
    import sound_design as sd
    assert sd.LIMIT['w_4ohm'] == 60.0 and sd.LIMIT_V == pytest.approx(15.49, abs=0.01)
    assert sd.AMP['name'] == 'Audiophonics LPA-S400ET'
    assert sd.AMP_V == pytest.approx(41.23, abs=0.01) and sd.AMP_A == pytest.approx(15.0, abs=1e-9)
    drv, best = pick
    lim = sd.limits(drv, best, drv['w']['sim'])
    cap = [k for k in lim if k.startswith('test-tone ceiling')]
    assert len(cap) == 1 and np.all(lim[cap[0]] == sd.LIMIT_V) and not any(k.startswith('amplifier') for k in lim)
    lim_a = sd.limits(drv, best, drv['w']['sim'], cap=sd.AMP_CAP)
    amp = [k for k in lim_a if k.startswith('amplifier')]
    assert len(amp) == 1 and np.all(lim_a[amp[0]] == sd.AMP_V) and not any(k.startswith('test-tone ceiling') for k in lim_a)
    _, zin = sy.transfers(best['x'], drv)
    assert sd.AMP_V / sd.AMP_A == pytest.approx(2.75, abs=0.01) and np.abs(zin).min() > sd.AMP_V / sd.AMP_A
    assert sd.AMP_V / np.abs(zin).min() == pytest.approx(12.6, abs=0.1)


def test_each_coax_section_is_held_to_its_share(pick):
    """limits(): the cone's share (23.7 V rms) on the mid's terminals, the tweeter's (14.6 V) on the tweeter's. The loudest
    sine, 1 m, listening window, with the amplifier's 41.2 V as the cap in place of the test-tone ceiling (cap=sd.AMP_CAP):
    the woofer's 150 W holds from 40 Hz to about 120 Hz, the amplifier from there to 6 kHz (the mid's share no longer binds:
    its series resistor is larger), the tweeter's share above; lowest above 3 kHz 102.0 dB at 11.8 kHz. The crossover's
    resistors are not in it: there they would be far past their ratings (test_parts_round.test_hot_resistor)."""
    import sound_design as sd
    drv, best = pick
    lim = sd.limits(drv, best, drv['w']['sim'], cap=sd.AMP_CAP)
    h, _ = sy.transfers(best['x'], drv)
    mid = [k for k in lim if k.startswith('mid power')]
    twe = [k for k in lim if k.startswith('tweeter power')]
    assert len(mid) == len(twe) == 1
    assert np.allclose(lim[mid[0]] * np.abs(h[1]), sd.coax_volts()['mid_v'])
    assert np.allclose(lim[twe[0]] * np.abs(h[2]), sd.coax_volts()['tweeter_v'])
    v, first = sd.envelope(lim)
    names = list(lim)
    win = window(sy.summary(best, drv)['r'])
    top = win + 20 * np.log10(v / 2.83)
    want = {30: (94.0, 'radiator travel'), 40: (99.9, 'woofer power'), 100: (102.4, 'woofer power'), 220: (105.6, 'amplifier'),
            300: (105.0, 'amplifier'), 500: (106.5, 'amplifier'), 1000: (104.2, 'amplifier'), 2000: (106.7, 'amplifier'),
            3000: (104.9, 'amplifier'), 5000: (105.8, 'amplifier'), 8000: (106.8, 'tweeter power'),
            10000: (102.9, 'tweeter power'), 12500: (103.3, 'tweeter power'), 16000: (104.2, 'tweeter power'),
            20000: (103.6, 'tweeter power')}
    for q, (db, name) in want.items():
        i = int(np.argmin(abs(F - q)))
        assert top[i] == pytest.approx(db, abs=0.1) and names[first[i]].startswith(name), q
    band = F > 3000
    j = int(np.argmin(top[band]))
    assert top[band][j] == pytest.approx(102.0, abs=0.1) and F[band][j] == pytest.approx(11800, rel=0.02)


def test_the_measured_unit_was_new():
    """SB's impedance file of the SB23CACS45-4 fitted (Re + one resonance + K (jw/6283)^n, complex): Re 3.65 ohm, Fs 33.6 Hz, Qms 8.06,
    Qes 0.60, K 2.50, n 0.77 at 1.0 % rms. The sheet's broken-in values: 3.3 ohm, 23 Hz, 6.0, 0.35. Only K and n are
    used (sb23cacs45_4/SOURCES.md)."""
    c = sy.sb_coil(sy.CERAMIC)
    assert c['Re'] == pytest.approx(3.65, abs=0.02) and c['fs'] == pytest.approx(33.6, abs=0.1)
    assert c['Qms'] == pytest.approx(8.06, abs=0.05) and c['Qes'] == pytest.approx(0.598, abs=0.005)
    assert c['K'] == pytest.approx(2.50, abs=0.02) and c['n'] == pytest.approx(0.769, abs=0.005) and c['rms_pct'] < 1.1
    w = sy.woofer(bp.WOOFERS[sy.CERAMIC])['drv']
    assert w['Re'] == 3.3 and w['ze_k'] == c['K'] and w['ze_n'] == c['n']


def test_the_coil_from_the_traced_impedance():
    """The SB23MFCL45-4's impedance, traced from its sheet, fitted: Re 3.19 ohm, Qms 8.3, Qes 0.37 (the sheet: 3.3, 7.7,
    0.36: a broken-in unit, unlike the ceramic's), K 7.13, n 0.73 at 1.4 % rms; K and n are used, with the sheet's Re."""
    c = sy.sb_coil()
    assert c['Re'] == pytest.approx(3.19, abs=0.03) and c['Qms'] == pytest.approx(8.3, abs=0.2) and c['Qes'] == pytest.approx(0.37, abs=0.01)
    assert c['K'] == pytest.approx(7.13, abs=0.05) and c['n'] == pytest.approx(0.725, abs=0.005) and c['rms_pct'] < 1.6
    w = sy.woofer()['drv']
    assert w['Re'] == 3.3 and w['ze_k'] == c['K'] and w['ze_n'] == c['n']


@pytest.mark.parametrize('name, shift', [('SB23MFCL45-4', -0.88), ('SB23CACS45-4', -0.92)])
def test_the_woofer_is_sbs_measurement_above_and_the_model_below(name, shift):
    """merged_response: SB's response from 700 Hz up, below 380 Hz the T/S model with the sheet's plain Le, moved to meet
    SB's level at 400-700 Hz. The same small move for both woofers is the check on the plain Le: with the coil fitted to the
    impedance it would be +0.6 dB for the ceramic and about +3.4 for the SB23MFCL45-4."""
    w = sy.woofer(bp.WOOFERS[name])
    assert w['model_shift_db'] == pytest.approx(shift, abs=0.02)
    f_m, db_m, _ = xo.read_curve(sy.SB_FILES[name][0])
    a = (F >= 700) & (F <= min(15000, f_m[-1]))
    assert np.abs(xo.db(w['half'])[a] - np.interp(np.log10(F[a]), np.log10(f_m), db_m)).max() < 0.05
    b = (F >= 20) & (F <= 380)
    sim = bp.simulate(bp.WOOFERS[name], 50.0, sy.pr_choice(bp.WOOFERS[name]), 2, F, ql=10.0, volts=2.83)
    model = xo.db(bp.RHO * sy.S * sim['U'] / (2 * np.pi)) + w['model_shift_db']
    assert np.abs(xo.db(w['half'])[b] - model[b]).max() < 0.2


def test_aluminium_and_ceramic_behave_alike_below_the_crossover():
    """Same motor, Fs, Vas and Qes on SB's sheets: the same bass shape from 20 to 100 Hz, and since 2026-12-27 nearly the
    same level, 0.26 dB apart: the aluminium's T/S model set to its sheet's 90 dB at 400 Hz, the ceramic's to SB's
    measured response, both with the plain Le. (1.78 dB apart while the ceramic's took the coil fitted to its impedance.)"""
    a = sy.woofer(bp.WOOFERS['SB23NBACS45-4'])['p']
    c = sy.woofer(bp.WOOFERS['SB23CACS45-4'])['p']
    d = xo.db(c) - xo.db(a)
    b = (F > 20) & (F < 100)
    assert d[b].mean() == pytest.approx(0.26, abs=0.05) and np.abs(d[b] - d[b].mean()).max() < 0.25


# ---- the coax: SICA 5.5 C 1.5 CP (Z002810), the owner's choice of 2026-12-19
def test_the_coax_is_the_5_5():
    c = sy.COAXES[sy.COAX]
    assert sy.COAX == 'Z002810'
    assert 1 / (2 * np.pi * np.sqrt(c['Mms'] * c['Cms'])) == pytest.approx(62.0, abs=0.3)      # the sheet's own fs
    assert 2 * np.pi * c['fs'] * c['Mms'] * c['Re'] / c['Bl'] ** 2 == pytest.approx(0.34, abs=0.01)   # the sheet's Qes


def test_the_mid_in_the_bubble_is_a_damped_closed_box():
    """In the bubble the 5.5 becomes a closed box: fc = fs sqrt(1 + Vas / V), Qtc = Qts sqrt(1 + Vas / V) = 0.43 with V
    the head as built (BUBBLE_L, 6.0 L: fc 85.6 Hz; 0.36 in the 14.1 L bubble of 2026-12-19). Its impedance peaks at fc
    at Re + Bl^2 / Rms (75.5 ohm), and an octave below fc its cone gives 7.5 dB less than at fc (ideal second-order
    high-pass; 7.2 in the 14.1 L bubble). The voice coil's own loss adds damping in the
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


def test_off_axis_comes_from_sicas_polar_plots():
    """SICA's polar plots (data sheet page 2, read 2026-12-24): the mid 2.9 dB down at 30 deg and 10.4 dB at 60 deg at
    3.2 kHz, the tweeter 11.8 dB down at 60 deg at 8 kHz; on axis nothing; between SICA's octaves interpolated on log f
    (the mid at 60 deg: 6.0 dB down at 1.6 kHz)."""
    at = lambda g, hz: 20 * np.log10(np.interp(np.log10(hz), np.log10(F), g))
    assert at(sy.polar_gain('woofer', 30), 3200) == pytest.approx(-2.9, abs=0.15)
    assert at(sy.polar_gain('woofer', 60), 3200) == pytest.approx(-10.4, abs=0.15)
    assert at(sy.polar_gain('tweeter', 60), 8000) == pytest.approx(-11.8, abs=0.15)
    assert np.allclose(sy.polar_gain('woofer', 0), 1.0) and np.allclose(sy.polar_gain('tweeter', 0), 1.0)
    assert at(sy.polar_gain('woofer', 60), math.sqrt(1600 * 3200)) == pytest.approx((-6.0 - 10.4) / 2, abs=0.15)


def test_timing_matches_the_head_as_built():
    # the woofer's acoustic centre behind the coax's and its centre below the coax's both come from the head's layout
    # (head/layout.py), not copies: the Q head's box front 1 mm behind the flat ring puts the offset at 1.55 mm, and the woofer
    # sits 232 mm under the coax's axis (spec 2026-12-24-q-head-design.md, sections 1 and 7; was 287)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'head'))
    import layout
    assert sy.WOOFER_BEHIND_M == pytest.approx(layout.acoustic_offset_mm() / 1000.0, abs=1e-6)
    assert layout.acoustic_offset_mm() == pytest.approx(31.42, abs=0.01)          # the SB23MFCL45-4, flush
    assert layout.acoustic_offset_mm('SB23CACS45-4') == pytest.approx(1.55, abs=0.01)
    assert sy.SPACING_M == pytest.approx(0.232, abs=1e-9)
    assert sy.SPACING_M == pytest.approx((layout.Z4 - layout.WOOFER_Z) / 1000.0, abs=1e-12)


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


def test_the_loudest_sine_at_the_test_tone_ceiling(pick):
    """At the test-tone ceiling (a 60 W sine into 4 ohm, 15.5 V at the amplifier; the owner's choice of 2026-12-26) the cap
    holds from 30 Hz up (from 61 Hz with the SB23CACS45-4, whose travel ran out first); below it the radiators' travel.
    The loudest sine, 1 m, listening window, fitted values: 96.2 dB at 40 Hz (94.9 with the ceramic), 96.9 at 50; from
    300 Hz to 16 kHz 95.5-99.2 dB (97.3-101.3 with the ceramic: the speaker is about 2 dB less sensitive)."""
    import sound_design as sd
    drv, best = pick
    lim = sd.limits(drv, best, drv['w']['sim'])
    v, first = sd.envelope(lim)
    names = list(lim)
    top = window(sy.summary(best, drv)['r']) + 20 * np.log10(v / 2.83)
    want = {25: (85.5, 'radiator travel'), 30: (93.8, 'test-tone ceiling'), 40: (96.2, 'test-tone ceiling'),
            50: (96.9, 'test-tone ceiling'), 80: (95.7, 'test-tone ceiling'), 150: (97.7, 'test-tone ceiling'),
            220: (97.0, 'test-tone ceiling'), 500: (98.0, 'test-tone ceiling'), 1000: (95.7, 'test-tone ceiling'),
            3000: (96.4, 'test-tone ceiling'), 8000: (99.0, 'test-tone ceiling'), 16000: (99.5, 'test-tone ceiling')}
    for q, (db, name) in want.items():
        i = int(np.argmin(abs(F - q)))
        assert top[i] == pytest.approx(db, abs=0.1) and names[first[i]].startswith(name), q
    capped = np.array([names[k].startswith('test-tone ceiling') for k in first])
    assert F[np.flatnonzero(~capped).max() + 1] == pytest.approx(29.9, abs=0.6) and np.all(v <= sd.LIMIT_V)
    band = (F > 300) & (F < 16000)
    assert top[band].min() == pytest.approx(95.5, abs=0.1) and top[band].max() == pytest.approx(99.2, abs=0.1)
