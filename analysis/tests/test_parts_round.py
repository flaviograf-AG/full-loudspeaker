"""Tests for parts_round.py: the fitted crossover rounded to stocked parts.

Values calibrated by running it first, then asserted: 2026-12-25, the crossover refit (the Q head and the box simulated, the
woofer 232 mm under the coax, L4 from 0.10 mH); quint-store's catalogue, one part per position (owner's option A), the
mid-tweeter crossing held at 3 kHz or above. (2026-12-24: the same without the head; 2026-12-23: other shops, 15
positions, 19 parts.) The held duties again 2026-12-26: SICA's 120 W shared by the coax's sections, and the speaker's
stated rating (60 W into 4 ohm, the owner's choice) as the cap, the owner's amplifier's 41.2 V beside it
(sound_design.limits); later that day the 60 W renamed the ceiling for test tones and sweeps (a sine), and the speaker's
power rating made a pink-noise one from how the crossover shares the power out (power_rating)."""
import json
import os
import re
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import parts_round as pr                                              # noqa: E402
import system as sy                                                   # noqa: E402


@pytest.fixture(scope='module')
def run():
    out, drv, best, rounded, chosen, spread = pr.main(write=False)
    return dict(out=out, drv=drv, best=best, rounded=rounded, chosen=chosen)


def test_rounded_sounds_like_the_fit(run):
    """stocked parts keep the window nearly as flat as the fitted values (rms 0.77 -> 0.84 dB, worst 2.19 -> 2.15 dB),
    the load a little higher (3.00 -> 3.07 ohm); the refit's level rises 0.63 dB, still under the woofer's own.
    (2026-12-24: 0.67 -> 0.73, 1.80 -> 1.94, 2.97 -> 3.07, 85.43 dB.)"""
    f, r = run['out']['fitted'], run['out']['rounded']
    assert f['window_rms_db'] == pytest.approx(0.77, abs=0.02)
    assert r['window_rms_db'] == pytest.approx(0.84, abs=0.02)
    assert r['window_dev_db'] == pytest.approx(2.15, abs=0.05)
    assert r['z_min_ohm'] == pytest.approx(3.07, abs=0.03)
    assert r['level_db'] == pytest.approx(85.34, abs=0.05)
    assert r['level_db'] <= sy.default_level(run['drv']) + 1e-9


def test_the_crossing_stays_above_sicas_minimum(run):
    """rounding moves the mid-tweeter crossing by up to a fiftieth of an octave: with the pins at 3.15 kHz it stays at
    3086 Hz (3129 Hz on 2026-12-24), above SICA's 3 kHz minimum for the tweeter"""
    r = sy.summary(dict(x=run['rounded']['x'], pol=run['rounded']['pol'], level=run['rounded']['level']), run['drv'],
                   net=pr.net_with(run['chosen']))['r']
    lv = [20 * np.log10(sy.pw_mean([r[a]['each'][k] for a in sy.WINDOW])) for k in (1, 2)]
    m = (sy.F > 2000) & (sy.F < 5000)
    hi = sy.F[m][np.argmin(np.abs(lv[0][m] - lv[1][m]))]
    assert sy.XO_MIN_HZ <= hi == pytest.approx(3086, rel=0.02)


def test_every_part_is_in_the_catalogue(run):
    """one stocked part per position, all from quint-store but the 50 W resistor (quint-store's largest is 20 W)"""
    cat = pr.CAT
    for p in run['out']['parts']:
        labels = {q['label'] for q in cat[p['family']]['parts']}
        assert len(p['items']) == 1 and p['items'][0]['label'] in labels, p['part']
        assert p['value'] == pytest.approx(p['items'][0]['value'], rel=1e-9)
        assert p['items'][0]['source'].startswith('https://quint-store.com/') == (p['part'] != 'Rz'), p['part']
    assert len(run['out']['parts']) == 14
    assert run['out']['parts_count'] == 14


def test_the_price(run):
    """quint-store's prices (incl. VAT, 2026-12-24) and RS Ireland's for the 50 W resistor: EUR 171.91 a speaker
    (179.88 before the refit of 2026-12-25)"""
    pz = run['out']['price']
    assert pz['eur_per_speaker'] == pytest.approx(sum(i['eur'] for p in run['out']['parts'] for i in p['items']), abs=0.005)
    assert pz['eur_per_speaker'] == pytest.approx(171.91, abs=0.01)
    assert pz['eur_pair'] == pytest.approx(2 * 171.91, abs=0.02)
    assert pz['unpriced'] == []


def test_the_choices(run):
    """the values chosen (calibrated): a change of catalogue or method shows here. The refit of 2026-12-25 changed four:
    L1 5.6 -> 6.8 mH, C2 82 -> 56 uF, L2 4.7 -> 6.8 mH, C3 5.1 -> 3.9 uF"""
    got = {p['part']: p['value'] for p in run['out']['parts']}
    assert got == {'L1': 6.8, 'C1': 150.0, 'C2': 56.0, 'L2': 6.8, 'L3': 1.0, 'C3': 3.9, 'Rm': 3.3, 'Rt': 4.3, 'C4': 2.7,
                   'L4': 0.12, 'C5': 18.0, 'Rz': 3.3, 'Lz': 15.0, 'Cz': 560.0}
    labels = {p['part']: p['items'][0]['label'] for p in run['out']['parts']}
    assert labels['L1'].startswith('Jantzen H-core 1.4 mm') and labels['Lz'].startswith('Jantzen H-core 1.4 mm')
    assert labels['L2'].startswith('Jantzen air 0.7 mm')          # the mid's shunt coil, 6.8 mH in 0.7 mm wire (1.0 mm before the refit)
    assert run['rounded']['pol'] == (1, -1, -1)


def test_electrolytic_loss():
    """ESR = DF / (w C): 0.10 / (2 pi 50 Hz 600 uF) = 0.53 ohm"""
    z = pr.Cdf(600e-6, 0.10)(np.array([50.0]))
    assert z.real[0] == pytest.approx(0.5305, abs=1e-3)
    assert z.imag[0] == pytest.approx(-5.305, abs=1e-2)


def test_walk_matches_the_ladder(run):
    """the voltage the walk finds on the woofer and the mid equals the ladder's transfer (xover.system)"""
    x, chosen, drv = run['rounded']['x'], run['chosen'], run['drv']
    h, zin = sy.transfers(x, drv, net=pr.net_with(chosen))
    vt = 20.0 * zin / (zin + 0.1)
    w, m, _ = pr.net_with(chosen)(x)
    for k, (lad, z) in enumerate(((w, drv['w']['z']), (m, drv['m']['z']))):
        v_load = pr.walk(lad, z, vt)[-1]['v']
        assert np.allclose(v_load, h[k] * 20.0, rtol=1e-9, atol=1e-12)


def test_capacitors_within_their_voltage(run):
    """at 100 W into 4 ohm (20 V rms sine), each capacitor's peak voltage below its rating"""
    st = run['out']['stress']
    for p in run['out']['parts']:
        if p['family'] in ('bipolar', 'film'):
            rating = min(float(re.search(r'(\d+) V', i['label']).group(1)) for i in p['items'])
            assert st[p['part']]['v_max'] * 2 ** 0.5 < rating, p['part']
    assert st['Cz']['v_max'] == pytest.approx(26.6, abs=0.3)


def test_hot_resistor(run):
    """the compensation resistor: 64 W from a 100 W sine at 50 Hz (over its 50 W: the heat sink plate, and no long
    full-power sine tests), under 1 W from 10 W of pink noise (music). (Before the refit of 2026-12-25: 67 W at 51 Hz,
    0.82 W.) Held to the test-tone ceiling (a 60 W sine into 4 ohm, 15.5 V) and the drivers' limits: 27.9 W at 62 Hz; at the
    amplifier's full 41.2 V the woofer's travel holds it instead, 32.9 W at 69 Hz (the figure before 2026-12-26)."""
    import sound_design as sd
    st = run['out']['stress']['Rz']
    assert st['p_sine_w'] == pytest.approx(64.4, abs=1.0)
    assert st['at_hz'] == pytest.approx(50, abs=2)
    assert st['p_pink10_w'] == pytest.approx(0.77, abs=0.005)
    held = run['out']['resistors']['Rz']
    assert held['p_max_w'] == pytest.approx(27.9, abs=0.1) and held['rated_w'] == 50 and held['at_hz'] == pytest.approx(62, abs=2)
    assert held['limit'].startswith('test-tone ceiling')
    full = pr.resistor_duty(run['rounded']['x'], run['drv'], run['chosen'], cap=sd.AMP_CAP)['Rz']
    assert full['p_max_w'] == pytest.approx(32.9, abs=0.1) and full['limit'].startswith('woofer travel')


def test_twenty_watt_resistors(run):
    """Rm and Rt are quint-store's largest, 20 W. A 100 W sine (20 V) puts 15.3 W in Rm at 562 Hz, inside it, and 28.4 W
    in Rt at 10.4 kHz, over it. Music (10 W of pink noise, sound_design.pink_mean as in power_rating since fix round 2
    of 2026-12-26; the whole speaker draws 4.93 W of it, 4.92 by the earlier unweighted sum) puts 0.45 and 0.59 W in
    them. (Before the refit of
    2026-12-25, Rm: 19.5 W at 463 Hz, 0.64 W. Without the floor on L4 the refit put 71 W in Rt at 8.1 kHz: system.LO.)
    Held to the test-tone ceiling (a 60 W sine into 4 ohm, 15.5 V; the owner's choice of 2026-12-26), both stay inside
    their 20 W: Rm 9.2 W at 562 Hz, Rt 17.0 W at 10.4 kHz. Above the ceiling, at the amplifier's full 41.2 V, the drivers'
    limits alone would allow 63.2 W in Rm at 483 Hz (the amplifier) and 69.9 W in Rt at 5.4 kHz (the tweeter's share
    of SICA's 120 W): both past their 20 W (the figures of 2026-12-26 before the ceiling)."""
    import sound_design as sd
    st = run['out']['stress']
    assert st['Rm']['p_sine_w'] == pytest.approx(15.3, abs=0.5) and st['Rm']['p_sine_w'] <= 20.0
    assert st['Rt']['p_sine_w'] == pytest.approx(28.4, abs=0.7)
    assert st['Rt']['at_hz'] == pytest.approx(10434, rel=0.05)
    assert st['Rm']['p_pink10_w'] == pytest.approx(0.45, abs=0.005) and st['Rt']['p_pink10_w'] == pytest.approx(0.59, abs=0.005)
    assert st['_total']['p_pink10_w'] == pytest.approx(4.93, abs=0.005)
    nd = pr.noise_duty(run['rounded']['x'], run['drv'], run['chosen'])         # one pink-noise mean for both
    for n in ('Rz', 'Rm', 'Rt'):
        assert st[n]['p_pink10_w'] == pytest.approx(40.0 * nd['heat'][n], abs=0.005), n
    assert st['_total']['p_pink10_w'] == pytest.approx(40.0 * nd['p_in'], abs=0.005)
    held = run['out']['resistors']
    assert held['Rm']['rated_w'] == held['Rt']['rated_w'] == 20
    assert held['Rm']['p_max_w'] == pytest.approx(9.2, abs=0.1) and held['Rm']['at_hz'] == pytest.approx(562, rel=0.03)
    assert held['Rt']['p_max_w'] == pytest.approx(17.0, abs=0.1) and held['Rt']['at_hz'] == pytest.approx(10434, rel=0.03)
    assert held['Rm']['limit'].startswith('test-tone ceiling') and held['Rt']['limit'].startswith('test-tone ceiling')
    full = pr.resistor_duty(run['rounded']['x'], run['drv'], run['chosen'], cap=sd.AMP_CAP)
    assert full['Rm']['p_max_w'] == pytest.approx(63.2, abs=0.1) and full['Rm']['at_hz'] == pytest.approx(483, rel=0.03)
    assert full['Rm']['limit'].startswith('amplifier')
    assert full['Rt']['p_max_w'] == pytest.approx(69.9, abs=0.1) and full['Rt']['at_hz'] == pytest.approx(5369, rel=0.03)
    assert full['Rt']['limit'].startswith('tweeter power')
    assert 'LPA-S400ET' in full['_basis'] and '41.2 V' in full['_basis']


def test_the_amplifier_current_does_not_bind_with_the_stocked_parts(run):
    """with the stocked parts the load's lowest is 3.07 ohm: the owner's amplifier at full voltage (41.2 V) would give
    13.4 A there, under its 15 A (450 W into 2 ohm); held to the test-tone ceiling (15.5 V) and the drivers' limits the
    speaker draws at most 4.19 A (62 Hz); at the amplifier's full voltage, 4.75 A (70 Hz)."""
    import sound_design as sd
    x, chosen, drv = run['rounded']['x'], run['chosen'], run['drv']
    _, zin = sy.transfers(x, drv, net=pr.net_with(chosen))
    assert sd.AMP_V / np.abs(zin).min() == pytest.approx(13.45, abs=0.05) and sd.AMP_V / np.abs(zin).min() < sd.AMP_A
    v, names, first, _ = pr.held(x, drv, chosen)
    i = v / np.abs(zin)
    assert i.max() == pytest.approx(4.19, abs=0.01) and sy.F[np.argmax(i)] == pytest.approx(62, abs=2)
    assert v.max() == pytest.approx(sd.LIMIT_V) and names[-1].startswith('test-tone ceiling')
    v, names, first, _ = pr.held(x, drv, chosen, cap=sd.AMP_CAP)
    i = v / np.abs(zin)
    assert i.max() == pytest.approx(4.75, abs=0.05) and sy.F[np.argmax(i)] == pytest.approx(70, abs=3)
    assert v.max() == pytest.approx(sd.AMP_V) and names[-1].startswith('amplifier')


def test_iron_coils_below_saturation(run):
    """the iron coils' heaviest duty (sine, held to the drivers' limits and the test-tone ceiling, 60 W into 4 ohm,
    15.5 V) against the one measured Jantzen P-core (MTG Designs, 1.0 mH 15 AWG) scaled to their inductance: neither
    reaches the scaled bound. L1 and Lz sit on a larger core than the measured coil (0.325 kg of iron against 0.252,
    Jantzen's list): the bound is taken as a lower one, reasoned, not measured (parts_round.IRON_TEST). L1 (6.8 mH
    since the refit of 2026-12-25): 4.15 A at 62 Hz against its bound of 6.37 A, margin 1.53, under the scaled 0.5 %
    distortion point (4.72 A); Lz 2.91 A at 62 Hz, margin 1.47, under its point (3.18 A). At the amplifier's full
    41.2 V, above the ceiling: L1 5.38 A at 196 Hz, 1.18, past its 0.5 % point; Lz 3.16 A at 69 Hz, 1.36, just under its
    point (with a 200 W amplifier: L1 5.02 A at 137 Hz, 1.27; 5.6 mH before the refit: 5.21 A at 164 Hz against
    7.01 A, 1.35)."""
    import sound_design as sd
    d = run['out']['iron_coils']
    assert d['L1']['i_max_a'] == pytest.approx(4.15, abs=0.01) and d['L1']['i_max_a'] < d['L1']['i_thd05_a']
    assert d['L1']['at_hz'] == pytest.approx(62, abs=2)
    assert d['L1']['amp_volts'] == pytest.approx(15.5, abs=0.05) and d['L1']['amp_volts'] <= round(sd.LIMIT_V, 1)
    assert d['L1']['limit'].startswith('test-tone ceiling')
    assert d['L1']['i_max_below_60hz_a'] == pytest.approx(3.97, abs=0.05)
    assert d['L1']['i_no_saturation_a'] == pytest.approx(16.6 / 6.8 ** 0.5, abs=0.01)
    assert d['L1']['margin'] == pytest.approx(1.53, abs=0.01)
    assert d['Lz']['i_max_a'] == pytest.approx(2.91, abs=0.01)
    assert d['Lz']['at_hz'] == pytest.approx(62, abs=2)
    assert d['Lz']['limit'].startswith('test-tone ceiling')
    assert d['Lz']['i_no_saturation_a'] == pytest.approx(16.6 / 15.0 ** 0.5, abs=0.01)
    assert d['Lz']['margin'] == pytest.approx(1.47, abs=0.01)
    full = pr.coil_duty(run['rounded']['x'], run['drv'], run['chosen'], cap=sd.AMP_CAP)
    assert full['L1']['i_max_a'] == pytest.approx(5.38, abs=0.01) and full['L1']['margin'] == pytest.approx(1.18, abs=0.01)
    assert full['Lz']['i_max_a'] == pytest.approx(3.16, abs=0.01) and full['Lz']['margin'] == pytest.approx(1.36, abs=0.01)
    assert d['Lz']['i_max_a'] < d['Lz']['i_thd05_a'] == pytest.approx(3.18, abs=0.005)
    assert d['L1']['i_thd05_a'] == pytest.approx(4.72, abs=0.005)
    assert full['L1']['i_max_a'] > full['L1']['i_thd05_a'] and full['Lz']['i_max_a'] < full['Lz']['i_thd05_a']


def test_every_part_inside_its_rating_at_the_test_tone_ceiling(run):
    """The ceiling for test tones and sweeps (owner, 2026-12-26: "I don't listen loud, so we can indicate a power limit
    of our choosing"): a 60 W sine into 4 ohm, 15.5 V rms at the amplifier. Held to it and to the drivers' limits, a
    sine at any frequency keeps every resistor inside its rating and both iron coils under their scaled bound: Rz 27.9
    of 50 W, Rm 9.2 of 20, Rt 17.0 of 20; L1 4.15 A, margin 1.53; Lz 2.91 A, margin 1.47 (the controller's scratch,
    reproduced)."""
    import sound_design as sd
    assert sd.LIMIT['w_4ohm'] == 60.0 and sd.LIMIT_V == pytest.approx(15.49, abs=0.01)
    res, coils = run['out']['resistors'], run['out']['iron_coils']
    for n in ('Rz', 'Rm', 'Rt'):
        assert res[n]['p_max_w'] <= res[n]['rated_w'], n
    for n in ('L1', 'Lz'):
        assert coils[n]['margin'] > 1.0, n
    assert res['Rz']['p_max_w'] == pytest.approx(27.9, abs=0.1) and res['Rm']['p_max_w'] == pytest.approx(9.2, abs=0.1)
    assert res['Rt']['p_max_w'] == pytest.approx(17.0, abs=0.1)
    assert coils['L1']['i_max_a'] == pytest.approx(4.15, abs=0.01) and coils['L1']['margin'] == pytest.approx(1.53, abs=0.01)
    assert coils['Lz']['i_max_a'] == pytest.approx(2.91, abs=0.01) and coils['Lz']['margin'] == pytest.approx(1.47, abs=0.01)
    assert '60 W into 4 ohm as a sine' in res['_basis'] and '15.5 V' in res['_basis'] and 'test tones' in coils['_basis']



def test_the_rating_leaves_margin(run):
    """The 60 W sine ceiling is the woofer's own rated power, and there every crossover part is inside its rating
    with margin. Not the highest such figure: a 70 W cap (16.7 V) still keeps every part inside (Rz 29.9 of 50 W, Rm
    10.7 of 20, Rt 19.9 of 20; L1 4.35 A, margin 1.46; Lz 3.01 A, 1.42); Rt is the first past its rating, from 70.5 W
    (fix round 1 of 2026-12-26, the review's check reproduced). The loudest sine at the 60 W ceiling with the stocked parts, 1 m,
    listening window: 97.96-102.20 dB from 300 Hz to 16 kHz (README, sound-design.md)."""
    import math
    import sound_design as sd
    import xover as xo
    x, drv, chosen = run['rounded']['x'], run['drv'], run['chosen']

    def cap(w):
        return dict(key='test-tone ceiling (%.1f W into 4 ohm)' % w, v=math.sqrt(w * 4.0), basis='%.1f W into 4 ohm' % w)

    res, coils = pr.resistor_duty(x, drv, chosen, cap=cap(70.0)), pr.coil_duty(x, drv, chosen, cap=cap(70.0))
    for n, w in (('Rz', 29.9), ('Rm', 10.7), ('Rt', 19.9)):
        assert res[n]['p_max_w'] == pytest.approx(w, abs=0.1) and res[n]['p_max_w'] <= res[n]['rated_w'], n
    for n, a, m in (('L1', 4.35, 1.46), ('Lz', 3.01, 1.42)):
        assert coils[n]['i_max_a'] == pytest.approx(a, abs=0.01) and coils[n]['margin'] == pytest.approx(m, abs=0.01), n

    def rt(w):
        v, names, first, el = pr.held(x, drv, chosen, cap(w))
        return float((np.abs(el['t'][0]['i']) ** 2 * x[pr.IDX['Rt']]).max())
    assert rt(70.4) < pr.CAT[dict(pr.PARTS)['Rt']]['watts'] < rt(70.5)
    for w in (70.5, 71.0):
        r = pr.resistor_duty(x, drv, chosen, cap=cap(w))
        assert r['Rz']['p_max_w'] <= r['Rz']['rated_w'] and r['Rm']['p_max_w'] <= r['Rm']['rated_w'], w
    r = sy.summary(run['rounded'], drv, net=pr.net_with(chosen))['r']
    v, names, first, el = pr.held(x, drv, chosen)
    top = xo.db(sy.pw_mean([r[a]['p'] for a in sy.WINDOW])) + 20 * np.log10(v / 2.83)
    band = (sy.F > 300) & (sy.F < 16000)
    assert v.max() == pytest.approx(sd.LIMIT_V)
    assert top[band].min() == pytest.approx(97.96, abs=0.01) and top[band].max() == pytest.approx(102.20, abs=0.01)


def test_the_power_rating_from_how_the_crossover_shares_pink_noise(run):
    """The speaker's power rating is the owner's, 120 W into 4 ohm (2026-12-26: "decided: max rated watts: 120"), of
    pink noise 20 Hz-20 kHz with SICA's 6 dB crest factor (its "Rated Power AES"), watts on the 4 ohm nominal. Against
    it, how the stocked crossover shares that noise out (owner, 2026-12-26: "for the power rating you need to consider
    the distribution of wattage as per the power limits imposed by crossover"): the most the parts allow is the first
    limit reached, each driver's and each resistor's heat and the radiators' published mechanical limit (SB's Xmech,
    11 mm; peaks twice the rms). The radiators reach it first, at 217.7 W (29.5 V); then the woofer's 60 W at 246 W,
    Rt 339 W, Rm 442 W, Rz 650 W, the tweeter's share 662 W, the mid's 803 W. The parts allow 210 W: 1.75 times the
    rating. At 120 W (21.91 V): woofer 10.81 V, 29.2 of 60 W; mid 9.16 of 23.7 V; tweeter 6.21 of 14.6 V (the coax 19.0
    of 120 W on its 6.45 ohm Zmin); the radiators 8.17 mm peak, under their usable 8.8 and their Xmech 11; Rz 9.2 of
    50 W, Rm 5.4 of 20, Rt 7.1 of 20; L1 6.10 A peak against 9.00 (reached at 262 W), Lz 3.35 against 6.06 (394 W);
    the real power drawn 59 W. The woofer swings 10.5 mm peak, 1.6 times its 6.5 mm Xmax (SB publishes no mechanical
    limit for it). Distortion, not heat: the woofer passes Xmax from 46 W of noise reaching down to 20 Hz (13.6 V),
    112 W from 30 Hz (21.1 V); the radiators their usable travel (80 % of Xmech) from 139 W (20 Hz), 762 W (30 Hz).
    From 30 Hz the woofer's heat and Rt tie, 319.2 and 319.5 W (the band's edges interpolated). The owner's amplifier
    clips a 6 dB-crest signal at 29.15 V rms, 212.5 W: over the rating, under the parts' first limit. (Recorded run of
    2026-12-26, fix round 2 with the owner's 120 W; the review's figures reproduced.)"""
    import math
    p = run['out']['power_rating']
    lim = p['limits']
    assert p['rated_w_4ohm'] == 120 and pr.RATED_W_4OHM == 120.0 and 'max rated watts: 120' in p['rated_by']
    assert p['rated_volts'] == pytest.approx(21.91, abs=0.005)
    assert p['first_limit'] == 'radiators' and p['first_limit_w_4ohm'] == pytest.approx(217.7, abs=0.05)
    assert lim['radiators']['volts'] == pytest.approx(29.5, abs=0.05)
    assert p['parts_allow_w_4ohm'] == 210 == 10 * math.floor(p['first_limit_w_4ohm'] / 10.0)
    assert p['rated_w_4ohm'] <= p['parts_allow_w_4ohm'] and p['inside'] is True and p['margin'] == pytest.approx(1.75, abs=0.005)
    for n, w in (('radiators', 218), ('woofer', 246), ('Rt', 339), ('Rm', 442), ('Rz', 650), ('tweeter', 662), ('mid', 803)):
        assert lim[n]['w_4ohm'] == w, n
    assert [n for n in lim] == ['radiators', 'woofer', 'Rt', 'Rm', 'Rz', 'tweeter', 'mid']
    assert lim['radiators']['kind'] == 'mechanical' and all(lim[n]['kind'] == 'heat' for n in lim if n != 'radiators')
    assert pr.radiator_xmech_mm() == 11 and '11 mm' in lim['radiators']['limit']
    at = p['at_rating']
    assert at['woofer']['w_4ohm'] == pytest.approx(29.2, abs=0.05) and at['woofer']['w_4ohm'] <= at['woofer']['limit_w']
    assert at['woofer']['volts'] == pytest.approx(10.81, abs=0.005)
    assert at['mid']['volts'] == pytest.approx(9.16, abs=0.005) and at['tweeter']['volts'] == pytest.approx(6.21, abs=0.005)
    assert at['coax_w_on_zmin'] == pytest.approx(19.0, abs=0.05) and at['coax_zmin_ohm'] == pytest.approx(6.45, abs=0.005)
    r = at['radiators']
    assert r['peak_mm'] == pytest.approx(8.17, abs=0.005) and r['peak_mm'] <= r['usable_mm'] == 8.8 and r['usable_mm'] < r['xmech_mm']
    for n, w in (('Rz', 9.2), ('Rm', 5.4), ('Rt', 7.1)):
        assert at[n]['w'] == pytest.approx(w, abs=0.05) and at[n]['w'] <= at[n]['rated_w'], n
    for n in ('mid', 'tweeter'):
        assert at[n]['volts'] <= at[n]['limit_volts'], n
    c = p['coils_at_rating']
    assert c['L1']['i_peak_a'] == pytest.approx(6.10, abs=0.005) and c['L1']['i_no_saturation_peak_a'] == pytest.approx(9.00, abs=0.005)
    assert c['Lz']['i_peak_a'] == pytest.approx(3.35, abs=0.005) and c['Lz']['i_no_saturation_peak_a'] == pytest.approx(6.06, abs=0.005)
    assert c['L1']['i_peak_a'] < c['L1']['i_no_saturation_peak_a'] and c['Lz']['i_peak_a'] < c['Lz']['i_no_saturation_peak_a']
    assert c['L1']['i_peak_a'] == pytest.approx(2 * c['L1']['i_rms_a'], abs=0.01)
    assert c['L1']['reached_at_w_4ohm'] == 262 and c['Lz']['reached_at_w_4ohm'] == 394
    assert p['real_power_w'] == 59
    tr = p['travel']
    assert tr['from_20hz']['woofer_xmax_w_4ohm'] == 46 and tr['from_20hz']['woofer_xmax_volts'] == pytest.approx(13.6, abs=0.05)
    assert tr['from_30hz']['woofer_xmax_w_4ohm'] == 112 and tr['from_30hz']['woofer_xmax_volts'] == pytest.approx(21.1, abs=0.05)
    assert tr['from_20hz']['radiator_usable_w_4ohm'] == 139 and tr['from_30hz']['radiator_usable_w_4ohm'] == 762
    assert p['rated_w_4ohm'] < tr['from_20hz']['radiator_usable_w_4ohm']
    assert tr['woofer_at_rating']['peak_mm'] == pytest.approx(10.5, abs=0.05) and tr['woofer_at_rating']['xmax_mm'] == 6.5
    assert tr['woofer_at_rating']['peak_mm'] / tr['woofer_at_rating']['xmax_mm'] == pytest.approx(1.6, abs=0.05)
    assert 'not published' in tr['woofer_at_rating']['xmech'] and 'distortion, not heat' in tr['note']
    f30 = p['from_30hz']
    assert f30['first_limit'] == 'woofer' and f30['first_limit_w_4ohm'] == pytest.approx(319.2, abs=0.05)
    assert f30['second_limit'] == 'Rt' and f30['second_limit_w_4ohm'] == pytest.approx(319.5, abs=0.05)
    assert 'optimistic' in p['peaks_note'] and 'Z002810' in p['definition'] and 'AES2' not in p['definition']
    clip = p['amplifier_clips']
    assert clip['volts'] == pytest.approx(29.15, abs=0.005) and clip['w_4ohm'] == pytest.approx(212.5, abs=0.05)
    assert p['rated_w_4ohm'] < clip['w_4ohm'] < p['first_limit_w_4ohm']


def test_pink_mean_interpolates_the_band_edges():
    """a band-limited mean takes the band's own edges, not the nearest grid points: the 30 Hz band starts at 30 Hz
    (the grid's next point is 30.30 Hz); on q = log10(f) the mean over 30 Hz-20 kHz is exactly the midpoint in log f"""
    import math
    import sound_design as sd
    f = sy.F
    assert f[f >= 30.0].min() == pytest.approx(30.30, abs=0.005)
    m = sd.pink_mean(f, np.log10(f), (30.0, 20000.0))
    assert m == pytest.approx((math.log10(30.0) + math.log10(20000.0)) / 2, abs=1e-9)
    assert sd.pink_mean(f, np.ones(len(f)), (30.0, 20000.0)) == pytest.approx(1.0, abs=1e-12)


def test_one_part_moves_what_the_parts_allow(run, monkeypatch):
    """what the parts allow comes from the parts: the 20 W resistors' rating halved (in-process) puts Rt first, at half
    its 339 W, before the radiators' 218 W, so the parts allow 160 W, still over the owner's 120 W; quartered, Rt is
    first at a quarter of it, the parts allow 80 W, and the check fails (inside False)"""
    x, drv, chosen = run['rounded']['x'], run['drv'], run['chosen']
    monkeypatch.setitem(pr.CAT['resistor_20w'], 'watts', 10)
    p = pr.power_rating(x, drv, chosen)
    assert p['first_limit'] == 'Rt' and p['limits']['Rt']['w_4ohm'] == pytest.approx(339 / 2, abs=1)
    assert p['parts_allow_w_4ohm'] == 160 and p['rated_w_4ohm'] == 120 and p['inside'] is True
    monkeypatch.setitem(pr.CAT['resistor_20w'], 'watts', 5)
    p = pr.power_rating(x, drv, chosen)
    assert p['first_limit'] == 'Rt' and p['limits']['Rt']['w_4ohm'] == pytest.approx(339 / 4, abs=1)
    assert p['parts_allow_w_4ohm'] == 80 and p['inside'] is False and p['margin'] < 1.0


def test_tolerance_spread(run):
    t = run['out']['tolerance']
    assert t['median'] == pytest.approx(2.19, abs=0.1)        # 1.99 before the refit of 2026-12-25
    assert t['max'] < 2.6
