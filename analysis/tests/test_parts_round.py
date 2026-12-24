"""Tests for parts_round.py: the fitted crossover rounded to stocked parts.

Values calibrated by running it first (2026-12-23, catalogue of that day), then asserted."""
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
    """stocked parts keep the window as flat as the fitted values, the load and the level nearly as they were"""
    f, r = run['out']['fitted'], run['out']['rounded']
    assert f['window_rms_db'] == pytest.approx(0.72, abs=0.02)
    assert r['window_rms_db'] == pytest.approx(0.72, abs=0.02)
    assert r['window_dev_db'] == pytest.approx(2.08, abs=0.05)
    assert r['z_min_ohm'] == pytest.approx(2.87, abs=0.03)
    assert r['level_db'] == pytest.approx(85.32, abs=0.05)
    assert f['level_db'] - r['level_db'] < 0.2


def test_every_part_is_in_the_catalogue(run):
    cat = pr.CAT
    for p in run['out']['parts']:
        labels = {q['label'] for q in cat[p['family']]['parts']}
        assert all(i['label'] in labels for i in p['items']), p['part']
        assert p['value'] == pytest.approx(sum(i['value'] for i in p['items']), rel=1e-9)
    assert len(run['out']['parts']) == 15
    assert run['out']['parts_count'] == 19


def test_the_choices(run):
    """the values chosen (calibrated): a change of catalogue or method shows here"""
    got = {p['part']: p['value'] for p in run['out']['parts']}
    assert got == {'L1': 5.6, 'C1': 180.0, 'C2': 150.0, 'L2': 4.0, 'L3': 0.82, 'C3': 5.17, 'R3': 0.47, 'Rm': 6.1, 'Rt': 3.9,
                   'C4': 1.72, 'L4': 0.22, 'C5': 12.0, 'Rz': 3.3, 'Lz': 15.0, 'Cz': 607.0}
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
    assert st['Cz']['v_max'] == pytest.approx(25.2, abs=0.3)


def test_hot_resistor(run):
    """the compensation resistor: 66 W from a 100 W sine at 50 Hz (over its 50 W: the heat sink plate, and no long
    full-power sine tests), under 1 W from 10 W of pink noise (music)"""
    st = run['out']['stress']['Rz']
    assert st['p_sine_w'] == pytest.approx(66.2, abs=1.0)
    assert st['at_hz'] == pytest.approx(50, abs=2)
    assert st['p_pink10_w'] == pytest.approx(0.86, abs=0.05)


def test_iron_coils_below_saturation(run):
    """the iron coils' heaviest duty (sine, held to the drivers' limits and a 200 W amplifier) against the one measured
    Jantzen P-core (MTG Designs, 1.0 mH 15 AWG) scaled to their inductance: neither reaches the scaled bound"""
    d = run['out']['iron_coils']
    assert d['L1']['i_max_a'] == pytest.approx(5.45, abs=0.15)
    assert d['L1']['at_hz'] == pytest.approx(162, abs=15)
    assert d['L1']['amp_volts'] <= 28.3
    assert d['L1']['i_max_below_60hz_a'] == pytest.approx(4.02, abs=0.15)
    assert d['L1']['i_no_saturation_a'] == pytest.approx(16.6 / 5.6 ** 0.5, abs=0.01)
    assert d['Lz']['i_max_a'] == pytest.approx(3.07, abs=0.15)
    assert d['Lz']['at_hz'] == pytest.approx(69, abs=5)
    assert d['Lz']['limit'].startswith('woofer travel')
    assert d['Lz']['i_no_saturation_a'] == pytest.approx(16.6 / 15.0 ** 0.5, abs=0.01)
    for n in ('L1', 'Lz'):
        assert d[n]['margin'] > 1.25, n


def test_tolerance_spread(run):
    t = run['out']['tolerance']
    assert t['median'] == pytest.approx(2.07, abs=0.1)
    assert t['max'] < 2.6
