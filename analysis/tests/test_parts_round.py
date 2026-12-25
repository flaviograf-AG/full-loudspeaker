"""Tests for parts_round.py: the fitted crossover rounded to stocked parts.

Values calibrated by running it first, then asserted: 2026-12-25, the crossover refit (the Q head and the box simulated, the
woofer 232 mm under the coax, L4 from 0.10 mH); quint-store's catalogue, one part per position (owner's option A), the
mid-tweeter crossing held at 3 kHz or above. (2026-12-24: the same without the head; 2026-12-23: other shops, 15
positions, 19 parts.)"""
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
    full-power sine tests), 33 W once the sine is held to the woofer's travel, under 1 W from 10 W of pink noise (music).
    (Before the refit of 2026-12-25: 67 W at 51 Hz, 0.82 W.)"""
    st = run['out']['stress']['Rz']
    assert st['p_sine_w'] == pytest.approx(64.4, abs=1.0)
    assert st['at_hz'] == pytest.approx(50, abs=2)
    assert st['p_pink10_w'] == pytest.approx(0.77, abs=0.05)
    held = run['out']['resistors']['Rz']
    assert held['p_max_w'] == pytest.approx(32.9, abs=1.0) and held['rated_w'] == 50
    assert held['limit'].startswith('woofer travel')


def test_twenty_watt_resistors(run):
    """Rm and Rt are quint-store's largest, 20 W. A 100 W sine (20 V) puts 15.3 W in Rm at 562 Hz, inside it, and 28.4 W
    in Rt at 10.4 kHz, over it: only a long loud sine near 10 kHz does that, and the tweeter behind Rt, with no published
    rating, would take as much. Music (10 W of pink noise) puts 0.45 and 0.59 W in them. (Before the refit of 2026-12-25,
    Rm: 19.5 W at 463 Hz, 0.64 W. Without the floor on L4 the refit put 71 W in Rt at 8.1 kHz: system.LO.)"""
    st = run['out']['stress']
    assert st['Rm']['p_sine_w'] == pytest.approx(15.3, abs=0.5) and st['Rm']['p_sine_w'] <= 20.0
    assert st['Rt']['p_sine_w'] == pytest.approx(28.4, abs=0.7)
    assert st['Rt']['at_hz'] == pytest.approx(10434, rel=0.05)
    assert st['Rm']['p_pink10_w'] == pytest.approx(0.45, abs=0.05) and st['Rt']['p_pink10_w'] == pytest.approx(0.59, abs=0.05)
    assert run['out']['resistors']['Rm']['rated_w'] == run['out']['resistors']['Rt']['rated_w'] == 20


def test_iron_coils_below_saturation(run):
    """the iron coils' heaviest duty (sine, held to the drivers' limits and a 200 W amplifier) against the one measured
    Jantzen P-core (MTG Designs, 1.0 mH 15 AWG) scaled to their inductance: neither reaches the scaled bound. L1 and Lz
    sit on a larger core than the measured coil (0.325 kg of iron against 0.252, Jantzen's list): the bound is taken as
    a lower one, reasoned, not measured (parts_round.IRON_TEST). Since the refit of 2026-12-25 L1 is 6.8 mH: 5.02 A at
    137 Hz against its bound of 6.37 A, margin 1.27 (5.6 mH before: 5.21 A at 164 Hz against 7.01 A, 1.35)"""
    d = run['out']['iron_coils']
    assert d['L1']['i_max_a'] == pytest.approx(5.02, abs=0.15)
    assert d['L1']['at_hz'] == pytest.approx(137, abs=15)
    assert d['L1']['amp_volts'] <= 28.3
    assert d['L1']['i_max_below_60hz_a'] == pytest.approx(3.97, abs=0.15)
    assert d['L1']['i_no_saturation_a'] == pytest.approx(16.6 / 6.8 ** 0.5, abs=0.01)
    assert d['Lz']['i_max_a'] == pytest.approx(3.16, abs=0.15)
    assert d['Lz']['at_hz'] == pytest.approx(69, abs=5)
    assert d['Lz']['limit'].startswith('woofer travel')
    assert d['Lz']['i_no_saturation_a'] == pytest.approx(16.6 / 15.0 ** 0.5, abs=0.01)
    for n in ('L1', 'Lz'):
        assert d[n]['margin'] > 1.25, n


def test_tolerance_spread(run):
    t = run['out']['tolerance']
    assert t['median'] == pytest.approx(2.19, abs=0.1)        # 1.99 before the refit of 2026-12-25
    assert t['max'] < 2.6
