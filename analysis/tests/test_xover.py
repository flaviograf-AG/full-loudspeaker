"""Checks of the passive crossover solver: textbook networks, then SICA's own crossover against SICA's measurement."""
import math, os, sys
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import xover as xo

F = np.logspace(1, math.log10(20000), 300)


def test_second_order_lowpass_into_a_resistor():
    L, C, R = 2e-3, 50e-6, 4.0
    h = xo.ladder([xo.series(xo.L(L)), xo.shunt(xo.C(C))], zload=np.full(F.shape, R, complex), f=F)['h']
    s = 2j * np.pi * F
    assert np.max(np.abs(h - 1 / (s * s * L * C + s * L / R + 1))) < 1e-12


def test_input_impedance_of_a_divider():
    r = xo.ladder([xo.series(xo.R(3.0)), xo.shunt(xo.R(6.0))], zload=np.full(F.shape, 6.0, complex), f=F)
    assert np.allclose(r['zin'], 6.0) and np.allclose(r['h'], 0.5)


def test_parallel_branches_share_the_amplifier_through_its_source_resistance():
    f = np.array([1000.0])
    b = [dict(net=[], zload=np.array([8.0 + 0j]), p=np.array([1.0 + 0j])),
         dict(net=[], zload=np.array([8.0 + 0j]), p=np.array([1.0 + 0j]))]
    sysr = xo.system(b, f, rs=4.0)
    assert sysr['zin'][0] == pytest.approx(4.0) and abs(sysr['p'][0]) == pytest.approx(1.0)   # 2 x 0.5 V


PAGES_5_5 = ("Known (2026-12-19): SICA's two pages for the 5.5 disagree. The driver page (8 L box) has the bare mid "
             "rising from 85.5 dB at 100-200 Hz to 89 dB at 400 Hz - 1 kHz; the crossover page (9 L box) has the filtered "
             "mid flat at 83.5 dB up to 1.3 kHz, while the filter takes only 1.5-3.5 dB at 400-700 Hz: 3.5-4.3 dB apart "
             "there (the 6.5's pages agree within 0.6 dB). From 1 to 3 kHz they agree (next test). The reading is right: "
             "the vector paths give 83.6 dB at 400 Hz, as the picture shows. Only a measurement can settle it.")


@pytest.mark.parametrize('code', ['Z004102', pytest.param('Z002810', marks=pytest.mark.xfail(strict=True, reason=PAGES_5_5))])
def test_sica_crossover_woofer_branch_matches_sicas_measurement(code):
    # Z004102 calibrated 2026-12-18: rms 1.3 dB, worst 2.8 dB. Traced curves carry about 0.5 dB each; the rest is
    # the difference between SICA's two pages (driver page 14/12/23, crossover page 27/06/2023, and two test boxes).
    r = xo.sica_check(code)
    assert r['woofer_rms_db'] < 1.5 and r['woofer_max_db'] < 3.0


def test_sica_5_5_crossover_woofer_branch_matches_from_1_to_3_khz():
    """Where SICA's two pages for the 5.5 agree, held to the 6.5's bar (calibrated 2026-12-19 by running it first:
    rms 1.0 dB, worst 2.2 dB, 1-3 kHz)."""
    r = xo.sica_check('Z002810')
    m = (r['f'] > 1000) & (r['f'] < 3000)
    d = xo.db(r['sim']['each'][0])[m] - r['meas']['sys_woofer'][m]
    assert np.sqrt(np.mean(d ** 2)) < 1.5 and np.abs(d).max() < 3.0


@pytest.mark.xfail(strict=True, reason=(
    "Known and investigated (2026-12-18): SICA's schematic on SICA's traced tweeter curve gives 4-6 dB more than "
    "SICA's traced measurement from 1.5 to 3 kHz and 1.6-1.8 dB more at 4-6 kHz. Not the solver (closed forms pass), "
    "not the tweeter's impedance (a resistive 6-8 ohm load changes it by under 1.5 dB above 2 kHz), not a misread "
    "order of the parts (all orders tried are worse at 3-4 kHz). The two data-sheet pages are of different dates; only "
    "a measurement can settle it. Consequence: the mid/tweeter crossover from traced data is a starting point."))
def test_sica_crossover_tweeter_branch_matches_sicas_measurement():
    r = xo.sica_check('Z004102')
    assert r['tweeter_rms_db'] < 1.5


@pytest.mark.xfail(strict=True, reason=(
    "The same as the 6.5's (2026-12-19): SICA's schematic ZC02810 on SICA's traced 5.5 tweeter curve gives 3-8 dB "
    "more than SICA's traced measurement from 1.5 to 3 kHz; within 1.6 dB from 4 to 10 kHz."))
def test_sica_5_5_crossover_tweeter_branch_matches_sicas_measurement():
    r = xo.sica_check('Z002810')
    assert r['tweeter_rms_db'] < 1.5
