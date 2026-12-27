"""Checks of the passive-radiator box model against closed forms (Small 1972/1973/1974, Thiele 1961).

A passive radiator with an endless moving mass is a sealed box; one with no suspension and no loss is a plain port.
Both limits have textbook transfer functions, so the model must reproduce them exactly.
"""
import math, os, sys
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bass_pr as bp

F = np.logspace(math.log10(10), math.log10(1000), 400)
DRV = dict(bp.WOOFER, Le=0.0)            # Le left out: the closed forms have none


def _norm_db(x):
    return 20 * np.log10(np.abs(x) / np.abs(x[-1]))


def _pressure(r):
    return 1j * r['f'] * r['U']           # far-field pressure goes with s*U; the closed forms describe pressure


def test_sealed_limit_matches_second_order_highpass():
    r = bp.simulate(DRV, vb_l=50.0, pr=dict(sd_cm2=200.0, mms_g=1e9, cms_mm_per_n=1.0, qms=1e9), n_pr=2,
                    ql=math.inf, f=F)
    alpha = DRV['Vas_L'] / 50.0
    fc, qtc = DRV['Fs'] * math.sqrt(1 + alpha), DRV['Qts'] * math.sqrt(1 + alpha)
    s = 2j * np.pi * F / (2 * np.pi * fc)
    ref = s ** 2 / (s ** 2 + s / qtc + 1)
    assert np.max(np.abs(_norm_db(_pressure(r)) - _norm_db(ref))) < 0.05


def test_port_limit_matches_thiele_fourth_order():
    fb = 30.0
    mmp = bp.mass_for_port(vb_l=50.0, sp_cm2=400.0, fb=fb)       # one "PR" of 400 cm2 = a port
    r = bp.simulate(DRV, vb_l=50.0, pr=dict(sd_cm2=400.0, mms_g=mmp * 1e3, cms_mm_per_n=1e9, qms=1e9), n_pr=1,
                    ql=math.inf, f=F)
    alpha, h, qt = DRV['Vas_L'] / 50.0, fb / DRV['Fs'], DRV['Qts']
    t0 = 1 / (2 * np.pi * math.sqrt(DRV['Fs'] * fb))
    s = 2j * np.pi * F * t0
    a1, a2, a3 = 1 / (math.sqrt(h) * qt), (alpha + 1 + h * h) / h, math.sqrt(h) / qt
    ref = s ** 4 / (s ** 4 + a1 * s ** 3 + a2 * s ** 2 + a3 * s + 1)
    assert np.max(np.abs(_norm_db(_pressure(r)) - _norm_db(ref))) < 0.05


def test_lossless_radiator_has_a_null_at_its_own_resonance():
    pr = dict(sd_cm2=200.0, mms_g=150.0, cms_mm_per_n=0.5, qms=1e9)
    fp = 1 / (2 * np.pi * math.sqrt(0.150 * 0.5e-3))
    f = np.array([fp, 200.0])
    r = bp.simulate(DRV, vb_l=50.0, pr=pr, n_pr=2, ql=math.inf, f=f)
    assert 20 * math.log10(abs(r['U'][0]) / abs(r['U'][1])) < -60


def test_passband_level_matches_small_efficiency():
    # Small 1972: eta0 = rho/(2 pi c) * Bl^2 Sd^2 / (Re Mms^2); half space at 1 m: SPL = 10 log10(eta0 P / (2 pi 1e-12))
    r = bp.simulate(DRV, vb_l=50.0, pr=None, n_pr=0, ql=math.inf, f=np.array([3000.0]), volts=2.83)
    sd, mms = DRV['Sd_cm2'] * 1e-4, DRV['Mms_g'] * 1e-3
    eta0 = bp.RHO / (2 * math.pi * bp.C) * DRV['Bl'] ** 2 * sd * sd / (DRV['Re'] * mms * mms)
    p_ac = eta0 * 2.83 ** 2 / DRV['Re']
    spl = 10 * math.log10(p_ac / (2 * math.pi) / (20e-6 ** 2 / (bp.RHO * bp.C)))
    assert r['spl_half_db'][0] == pytest.approx(spl, abs=0.05)


def test_excursion_of_sealed_box_at_low_frequency():
    # Far below resonance the cone is held by the springs of driver and air: x = Bl*V/Re * C_total
    r = bp.simulate(DRV, vb_l=50.0, pr=None, n_pr=0, ql=math.inf, f=np.array([1.0]), volts=1.0)
    cms = DRV['Cms_mm_per_n'] * 1e-3
    cab = 0.050 / (bp.RHO * bp.C ** 2)
    sd = DRV['Sd_cm2'] * 1e-4
    c_tot = 1 / (1 / cms + sd * sd / cab)
    # xd_mm is the peak excursion for an rms drive: sqrt(2) times the rms value
    assert r['xd_mm'][0] == pytest.approx(math.sqrt(2) * DRV['Bl'] / DRV['Re'] * c_tot * 1e3, rel=0.01)


# the owner's simulator, checked out in the folder next to this project
SIM = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'loudspeaker-sim',
                                    'solver', 'target', 'debug', 'loudspeaker-solver.exe'))


@pytest.mark.skipif(not os.path.exists(SIM), reason="owner's simulator not built on this machine")
def test_agrees_with_the_owners_simulator():
    import json, subprocess
    pr = dict(sd_cm2=400.0, mms_g=300.0, cms_mm_per_n=0.5, rms=2.0)
    inp = {'driver': {'fs_hz': 27, 're_ohm': 3.3, 'le_h': 0.29e-3, 'qes': 0.32, 'qms': 5.55, 'vas_m3': 0.0875,
                      'sd_m2': 0.0216, 'xmax_m': 0.0065, 'ke': 0},
           'enclosure': {'type': 'PassiveRadiator', 'volume_m3': 0.05, 'pr_sd_m2': 0.04, 'pr_cms': 0.0005,
                         'pr_mms_kg': 0.3, 'pr_rms': 2.0, 'ql': 1e7},
           'freq_start_hz': 15, 'freq_end_hz': 300, 'freq_points': 40, 'drive_voltage_rms': 2.83}
    out = json.loads(subprocess.run([SIM], input=json.dumps(inp), capture_output=True, text=True, check=True).stdout)
    f = np.array(out['frequencies_hz'])
    r = bp.simulate(bp.WOOFER, vb_l=50.0, pr=pr, n_pr=1, ql=math.inf, f=f)
    assert np.max(np.abs(r['spl_half_db'] - np.array(out['spl_db']))) < 0.1
    assert np.max(np.abs(np.abs(r['Z']) / np.array(out['impedance_ohm']) - 1)) < 0.01
    # The simulator labels its excursion "peak" but computes it from the rms drive: ours is sqrt(2) larger
    assert np.max(np.abs(r['xd_mm'] / np.array(out['cone_displacement_mm']) / math.sqrt(2) - 1)) < 0.01


def test_added_mass_leaves_the_radiators_friction_alone():
    """Qms is published for the radiator as supplied; a weight bolted on changes its mass, not its suspension's loss
    (Small 1974: Rmp is a property of the suspension). Until 2026-12-27 the sheet's Qms was kept with the added mass, which
    raised the friction by sqrt(total/supplied), 21 % at 35 g; found by comparing with Speaker Box Genius 2.1.0."""
    bare = bp.weighted(76.7, 216.0, 0.83, 6.8, 0.0)
    loaded = bp.weighted(76.7, 216.0, 0.83, 6.8, 35.0)
    assert bp._pr_mech(loaded)[2] == pytest.approx(bp._pr_mech(bare)[2])
    assert bp._pr_mech(bare)[2] == pytest.approx(math.sqrt(0.0767 / 0.83e-3) / 6.8)
    assert loaded['mms_g'] == pytest.approx(111.7)
    assert loaded['qms'] == pytest.approx(6.8 * math.sqrt(111.7 / 76.7))


def test_the_design_uses_it():
    import bass_options as bo
    import system as sy
    want = math.sqrt(0.0767 / 0.83e-3) / 6.8
    drv = bp.WOOFERS[sy.PICK]
    assert bp._pr_mech(sy.pr_choice(drv))[2] == pytest.approx(want)
    pr = [p for p in bo.radiators() if p['model'] == sy.PR_MODEL][0]
    f, got = bo.F, bo.evaluate(pr, 35.0, drv)['r']
    ref = bp.simulate(drv, bo.VB_L, dict(sd_cm2=216.0, mms_g=111.7, cms_mm_per_n=0.83, rms=want), 2, f, ql=bo.QL)
    assert np.allclose(got['spl_half_db'], ref['spl_half_db'])
