"""Tests for parts_round.py: the fitted crossover rounded to stocked parts.

Values calibrated by running it first, then asserted: 2026-12-25, the crossover refit (the Q head and the box simulated, the
woofer 232 mm under the coax, L4 from 0.10 mH); quint-store's catalogue, one part per position (owner's option A), the
mid-tweeter crossing held at 3 kHz or above. (2026-12-24: the same without the head; 2026-12-23: other shops, 15
positions, 19 parts.) The held duties again 2026-12-26: SICA's 120 W shared by the coax's sections, and the speaker's
stated rating (60 W into 4 ohm, the owner's choice) as the cap, the owner's amplifier's 41.2 V beside it
(sound_design.limits); later that day the 60 W renamed the ceiling for test tones and sweeps (a sine), and the speaker's
power rating made a pink-noise one from how the crossover shares the power out (power_rating). All again 2026-12-27: the
SB23MFCL45-4, one series resistor Rw in place of the compensation network (the ceramic's figures: git, before that day)."""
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
    """stocked parts keep the window as flat as the fitted values (rms 0.79 -> 0.78 dB, worst 1.90 -> 1.85 dB) and the
    load as high (3.27 -> 3.28 ohm); the level falls 0.6 dB to 82.00 dB"""
    f, r = run['out']['fitted'], run['out']['rounded']
    assert f['window_rms_db'] == pytest.approx(0.79, abs=0.02)
    assert r['window_rms_db'] == pytest.approx(0.78, abs=0.02)
    assert r['window_dev_db'] == pytest.approx(1.85, abs=0.05)
    assert r['z_min_ohm'] == pytest.approx(3.28, abs=0.03)
    assert r['level_db'] == pytest.approx(82.00, abs=0.05)
    assert r['level_db'] <= sy.default_level(run['drv']) + 1e-9


def test_the_crossing_stays_above_sicas_minimum(run):
    """the woofer and mid cross at 219 Hz; the tweeter first reaches the mid at 3173 Hz, above SICA's 3 kHz minimum for it
    (they then run within 1.2 dB of each other to 4.2 kHz), and below 3 kHz stays at least 1.7 dB under it"""
    import sound_design as sd
    r = sy.summary(dict(x=run['rounded']['x'], pol=run['rounded']['pol'], level=run['rounded']['level']), run['drv'],
                   net=pr.net_with(run['chosen']))['r']
    lv = [20 * np.log10(sy.pw_mean([r[a]['each'][k] for a in sy.WINDOW])) for k in range(3)]
    assert sd.crossings(lv[0], lv[1], 60, 1000) == [pytest.approx(219, abs=3)]
    assert sy.XO_MIN_HZ <= sd.crossings(lv[1], lv[2], 800, 8000)[0] == pytest.approx(3173, rel=0.02)
    below = (sy.F > 800) & (sy.F < sy.XO_MIN_HZ)
    assert (lv[1] - lv[2])[below].min() > 1.7


def test_every_part_is_in_the_catalogue(run):
    """one stocked part per position, all from quint-store but the 50 W resistor (quint-store's largest is 20 W)"""
    cat = pr.CAT
    for p in run['out']['parts']:
        labels = {q['label'] for q in cat[p['family']]['parts']}
        assert len(p['items']) == 1 and p['items'][0]['label'] in labels, p['part']
        assert p['value'] == pytest.approx(p['items'][0]['value'], rel=1e-9)
        assert p['items'][0]['source'].startswith('https://quint-store.com/') == (p['part'] != 'Rw'), p['part']
    assert len(run['out']['parts']) == 12
    assert run['out']['parts_count'] == 12


def test_the_price(run):
    """quint-store's prices (incl. VAT, 2026-12-24) and RS Ireland's for the 50 W resistor: EUR 103.66 a speaker
    (171.91 with the SB23CACS45-4 and its compensation network)"""
    pz = run['out']['price']
    assert pz['eur_per_speaker'] == pytest.approx(sum(i['eur'] for p in run['out']['parts'] for i in p['items']), abs=0.005)
    assert pz['eur_per_speaker'] == pytest.approx(103.66, abs=0.01)
    assert pz['eur_pair'] == pytest.approx(2 * 103.66, abs=0.02)
    assert pz['unpriced'] == []


def test_the_choices(run):
    """the values chosen (calibrated): a change of catalogue or method shows here"""
    got = {p['part']: p['value'] for p in run['out']['parts']}
    assert got == {'L1': 5.6, 'C1': 330.0, 'C2': 39.0, 'L2': 10.0, 'L3': 1.5, 'C3': 3.3, 'Rm': 6.2, 'Rt': 7.5, 'C4': 1.8,
                   'L4': 0.12, 'C5': 12.0, 'Rw': 1.5}
    labels = {p['part']: p['items'][0]['label'] for p in run['out']['parts']}
    assert labels['L1'].startswith('Jantzen H-core 1.4 mm') and labels['Rw'].startswith('Arcol HS50')
    assert labels['L2'].startswith('Jantzen air 0.7 mm')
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
    assert st['C1']['v_max'] == pytest.approx(22.4, abs=0.3)


def test_hot_resistor(run):
    """Rw carries all the woofer's current: 50.3 W from a 100 W sine at 73 Hz, 0.93 W from 10 W of pink noise (music). Held
    to the test-tone ceiling (15.5 V): 30.2 W of its 50, on its heat sink plate. The ceiling matters more than it did: at the
    amplifier's full 41.2 V a steady tone near 119 Hz would put 141 W in it before the woofer's own limit (33 W in the
    compensation resistor it replaced, where the ceramic's travel ran out first)."""
    import sound_design as sd
    st = run['out']['stress']['Rw']
    assert st['p_sine_w'] == pytest.approx(50.3, abs=0.5) and st['at_hz'] == pytest.approx(73, abs=2)
    assert st['p_pink10_w'] == pytest.approx(0.93, abs=0.005)
    held = run['out']['resistors']['Rw']
    assert held['p_max_w'] == pytest.approx(30.2, abs=0.1) and held['rated_w'] == 50 and held['at_hz'] == pytest.approx(73, abs=2)
    assert held['limit'].startswith('test-tone ceiling')
    full = pr.resistor_duty(run['rounded']['x'], run['drv'], run['chosen'], cap=sd.AMP_CAP)['Rw']
    assert full['p_max_w'] == pytest.approx(141.4, abs=0.5) and full['limit'].startswith('woofer power')


def test_twenty_watt_resistors(run):
    """Rm and Rt are quint-store's largest, 20 W. A 100 W sine (20 V) puts 13.9 W in Rm at 594 Hz and 22.3 W in Rt at
    13.4 kHz, over its 20; held to the test-tone ceiling (15.5 V) 8.3 and 13.4 W, inside. Pink noise of 10 W: 0.41 and
    0.45 W of the 3.79 W the speaker draws. At the amplifier's full 41.2 V: 58.9 and 74.4 W, both far past."""
    import sound_design as sd
    st = run['out']['stress']
    assert st['Rm']['p_sine_w'] == pytest.approx(13.9, abs=0.3) and st['Rt']['p_sine_w'] == pytest.approx(22.3, abs=0.5)
    assert st['Rm']['p_pink10_w'] == pytest.approx(0.41, abs=0.005) and st['Rt']['p_pink10_w'] == pytest.approx(0.45, abs=0.005)
    assert st['_total']['p_pink10_w'] == pytest.approx(3.79, abs=0.005)
    nd = pr.noise_duty(run['rounded']['x'], run['drv'], run['chosen'])         # one pink-noise mean for both
    for n in ('Rw', 'Rm', 'Rt'):
        assert st[n]['p_pink10_w'] == pytest.approx(40.0 * nd['heat'][n], abs=0.005), n
    assert st['_total']['p_pink10_w'] == pytest.approx(40.0 * nd['p_in'], abs=0.005)
    held = run['out']['resistors']
    assert held['Rm']['rated_w'] == held['Rt']['rated_w'] == 20
    assert held['Rm']['p_max_w'] == pytest.approx(8.3, abs=0.1) and held['Rm']['at_hz'] == pytest.approx(594, rel=0.03)
    assert held['Rt']['p_max_w'] == pytest.approx(13.4, abs=0.1) and held['Rt']['at_hz'] == pytest.approx(13387, rel=0.03)
    assert held['Rm']['limit'].startswith('test-tone ceiling') and held['Rt']['limit'].startswith('test-tone ceiling')
    full = pr.resistor_duty(run['rounded']['x'], run['drv'], run['chosen'], cap=sd.AMP_CAP)
    assert full['Rm']['p_max_w'] == pytest.approx(58.9, abs=0.2) and full['Rm']['limit'].startswith('amplifier')
    assert full['Rt']['p_max_w'] == pytest.approx(74.4, abs=0.2) and full['Rt']['limit'].startswith('tweeter power')
    assert 'LPA-S400ET' in full['_basis'] and '41.2 V' in full['_basis']


def test_the_amplifier_current_does_not_bind_with_the_stocked_parts(run):
    """with the stocked parts the load's lowest is 3.28 ohm: the owner's amplifier at full voltage (41.2 V) would give
    12.6 A there, under its 15 A; held to the test-tone ceiling (15.5 V) the speaker draws at most 4.73 A (71 Hz); at the
    amplifier's full voltage and the drivers' limits 9.9 A (119 Hz)."""
    import sound_design as sd
    x, chosen, drv = run['rounded']['x'], run['chosen'], run['drv']
    _, zin = sy.transfers(x, drv, net=pr.net_with(chosen))
    assert sd.AMP_V / np.abs(zin).min() == pytest.approx(12.58, abs=0.05) and sd.AMP_V / np.abs(zin).min() < sd.AMP_A
    v, names, first, _ = pr.held(x, drv, chosen)
    i = v / np.abs(zin)
    assert i.max() == pytest.approx(4.73, abs=0.01) and sy.F[np.argmax(i)] == pytest.approx(71, abs=2)
    assert v.max() == pytest.approx(sd.LIMIT_V) and names[-1].startswith('test-tone ceiling')
    v, names, first, _ = pr.held(x, drv, chosen, cap=sd.AMP_CAP)
    i = v / np.abs(zin)
    assert i.max() == pytest.approx(9.90, abs=0.05) and sy.F[np.argmax(i)] == pytest.approx(119, abs=3) and i.max() < sd.AMP_A
    assert v.max() == pytest.approx(sd.AMP_V) and names[-1].startswith('amplifier')


def test_iron_coils_below_saturation(run):
    """L1's heaviest duty (sine, held to the drivers' limits and the test-tone ceiling, 15.5 V) against the one measured
    Jantzen P-core (MTG Designs, 1.0 mH 15 AWG) scaled to its inductance (parts_round.IRON_TEST; its core is larger, so a
    lower bound, reasoned): 4.48 A at 73 Hz against 7.01 A, margin 1.56, under the scaled 0.5 % distortion point (5.20 A).
    At the amplifier's full 41.2 V, above the ceiling: 9.71 A at 119 Hz, past the bound (margin 0.72)."""
    import sound_design as sd
    d = run['out']['iron_coils']
    assert [k for k in d if k[0] != '_'] == ['L1']
    assert d['L1']['i_max_a'] == pytest.approx(4.48, abs=0.01) and d['L1']['at_hz'] == pytest.approx(73, abs=2)
    assert d['L1']['i_max_a'] < d['L1']['i_thd05_a'] == pytest.approx(5.20, abs=0.005)
    assert d['L1']['amp_volts'] == pytest.approx(15.5, abs=0.05) and d['L1']['amp_volts'] <= round(sd.LIMIT_V, 1)
    assert d['L1']['limit'].startswith('test-tone ceiling')
    assert d['L1']['i_max_below_60hz_a'] == pytest.approx(4.13, abs=0.05)
    assert d['L1']['i_no_saturation_a'] == pytest.approx(16.6 / 5.6 ** 0.5, abs=0.01)
    assert d['L1']['margin'] == pytest.approx(1.56, abs=0.01)
    full = pr.coil_duty(run['rounded']['x'], run['drv'], run['chosen'], cap=sd.AMP_CAP)
    assert full['L1']['i_max_a'] == pytest.approx(9.71, abs=0.03) and full['L1']['margin'] == pytest.approx(0.72, abs=0.01)


def test_every_part_inside_its_rating_at_the_test_tone_ceiling(run):
    """The ceiling for test tones and sweeps (owner, 2026-12-26: "I don't listen loud, so we can indicate a power limit
    of our choosing"): a 60 W sine into 4 ohm, 15.5 V rms at the amplifier. Held to it, a sine at any frequency keeps
    every resistor inside its rating and L1 under its scaled bound."""
    import sound_design as sd
    assert sd.LIMIT['w_4ohm'] == 60.0 and sd.LIMIT_V == pytest.approx(15.49, abs=0.01)
    res, coils = run['out']['resistors'], run['out']['iron_coils']
    for n in ('Rw', 'Rm', 'Rt'):
        assert res[n]['p_max_w'] <= res[n]['rated_w'], n
    assert coils['L1']['margin'] > 1.0
    assert '60 W into 4 ohm as a sine' in res['_basis'] and '15.5 V' in res['_basis'] and 'test tones' in coils['_basis']


def test_the_rating_leaves_margin(run):
    """The 60 W sine ceiling is the owner's; every crossover part is inside its rating there with margin: Rt is the first
    past its own, from 90 W (18.9 V), then Rw from 99.5 W. The loudest sine at the ceiling with the stocked parts, 1 m,
    listening window: 94.91-99.08 dB from 300 Hz to 16 kHz (README, sound-design.md)."""
    import math
    import sound_design as sd
    import xover as xo
    x, drv, chosen = run['rounded']['x'], run['drv'], run['chosen']

    def duty(w):
        c = dict(key='test-tone ceiling (%.1f W into 4 ohm)' % w, v=math.sqrt(w * 4.0), basis='%.1f W into 4 ohm' % w)
        r = pr.resistor_duty(x, drv, chosen, cap=c)
        return {n: r[n]['p_max_w'] / r[n]['rated_w'] for n in pr.RESISTOR_AT}
    assert max(duty(88.0).values()) < 1.0
    assert duty(91.0)['Rt'] > 1.0 > duty(91.0)['Rw'] and duty(101.0)['Rw'] > 1.0 > duty(101.0)['Rm']
    r = sy.summary(run['rounded'], drv, net=pr.net_with(chosen))['r']
    v, names, first, el = pr.held(x, drv, chosen)
    top = xo.db(sy.pw_mean([r[a]['p'] for a in sy.WINDOW])) + 20 * np.log10(v / 2.83)
    band = (sy.F > 300) & (sy.F < 16000)
    assert v.max() == pytest.approx(sd.LIMIT_V)
    assert top[band].min() == pytest.approx(94.91, abs=0.02) and top[band].max() == pytest.approx(99.08, abs=0.02)


def test_the_power_rating_from_how_the_crossover_shares_pink_noise(run):
    """The speaker's power rating is the owner's, 120 W into 4 ohm (2026-12-26: "decided: max rated watts: 120"), of
    pink noise 20 Hz-20 kHz with SICA's 6 dB crest factor, watts on the 4 ohm nominal. Against it, how the stocked
    crossover shares that noise out: the first limit reached is now a resistor's heat, Rt at 448 W, then Rm 489, the
    radiators' Xmech 511, Rw 540, the woofer's 150 W 619, the tweeter's share 1384, the mid's 1551. The parts allow 440 W, 3.67
    times the rating (210 W with the SB23CACS45-4, the radiators first). At 120 W (21.91 V): woofer 29.1 of 150 W, 6.7 mm
    peak inside its 12 mm Xmax (the ceramic 10.5 of 6.5); mid 6.59 of 23.7 V; tweeter 4.29 of 14.6 V; radiators 5.33 mm peak
    of 8.8 usable; Rw 11.1 of 50 W, Rm 4.9 and Rt 5.4 of 20; L1 5.44 A peak against 9.92; 45 W really drawn. The owner's
    amplifier clips such a signal at 212.5 W, before any part's limit."""
    p = run['out']['power_rating']
    lim = p['limits']
    assert p['rated_w_4ohm'] == 120 and pr.RATED_W_4OHM == 120.0 and 'max rated watts: 120' in p['rated_by']
    assert p['rated_volts'] == pytest.approx(21.91, abs=0.005)
    assert p['first_limit'] == 'Rt' and p['first_limit_w_4ohm'] == pytest.approx(447.6, abs=0.5)
    assert p['parts_allow_w_4ohm'] == 440 and p['inside'] is True and p['margin'] == pytest.approx(3.67, abs=0.005)
    assert [n for n in lim][:2] == ['Rt', 'Rm'] and [n for n in lim][4:] == ['woofer', 'tweeter', 'mid']
    for n, w in (('Rt', 448), ('Rm', 489), ('radiators', 511), ('Rw', 540), ('woofer', 619), ('tweeter', 1384), ('mid', 1551)):
        assert lim[n]['w_4ohm'] == pytest.approx(w, abs=1), n
    assert lim['radiators']['kind'] == 'mechanical' and all(lim[n]['kind'] == 'heat' for n in lim if n != 'radiators')
    assert pr.radiator_xmech_mm() == 11 and '11 mm' in lim['radiators']['limit'] and '150 W' in lim['woofer']['limit']
    at = p['at_rating']
    assert at['woofer']['w_4ohm'] == pytest.approx(29.1, abs=0.05) and at['woofer']['limit_w'] == 150
    assert at['mid']['volts'] == pytest.approx(6.59, abs=0.005) and at['tweeter']['volts'] == pytest.approx(4.29, abs=0.005)
    assert at['coax_w_on_zmin'] == pytest.approx(9.6, abs=0.05) and at['coax_zmin_ohm'] == pytest.approx(6.45, abs=0.005)
    r = at['radiators']
    assert r['peak_mm'] == pytest.approx(5.33, abs=0.01) and r['peak_mm'] <= r['usable_mm'] == 8.8 and r['usable_mm'] < r['xmech_mm']
    for n, w in (('Rw', 11.1), ('Rm', 4.9), ('Rt', 5.4)):
        assert at[n]['w'] == pytest.approx(w, abs=0.05) and at[n]['w'] <= at[n]['rated_w'], n
    for n in ('mid', 'tweeter'):
        assert at[n]['volts'] <= at[n]['limit_volts'], n
    c = p['coils_at_rating']
    assert c['L1']['i_peak_a'] == pytest.approx(5.44, abs=0.01) and c['L1']['i_no_saturation_peak_a'] == pytest.approx(9.92, abs=0.005)
    assert c['L1']['i_peak_a'] == pytest.approx(2 * c['L1']['i_rms_a'], abs=0.01) and c['L1']['reached_at_w_4ohm'] == pytest.approx(399, abs=1)
    assert p['real_power_w'] == 45
    tr = p['travel']
    assert tr['from_20hz']['woofer_xmax_w_4ohm'] == pytest.approx(380, abs=1) and tr['from_20hz']['radiator_usable_w_4ohm'] == pytest.approx(327, abs=1)
    assert p['rated_w_4ohm'] < min(tr['from_20hz']['woofer_xmax_w_4ohm'], tr['from_20hz']['radiator_usable_w_4ohm'])
    assert tr['woofer_at_rating']['peak_mm'] == pytest.approx(6.7, abs=0.05) and tr['woofer_at_rating']['xmax_mm'] == 12.0
    assert 'not published' in tr['woofer_at_rating']['xmech'] and 'distortion, not heat' in tr['note']
    f30 = p['from_30hz']
    assert f30['first_limit'] == 'Rt' and f30['first_limit_w_4ohm'] == pytest.approx(421.3, abs=0.5)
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
    """what the parts allow comes from the parts: the 20 W resistors' rating halved (in-process) halves it, 448 to 224 W, so
    220 W, still over the owner's 120 W; at a fifth (4 W) the parts allow 80 W and the check fails (inside False)"""
    x, drv, chosen = run['rounded']['x'], run['drv'], run['chosen']
    monkeypatch.setitem(pr.CAT['resistor_20w'], 'watts', 10)
    p = pr.power_rating(x, drv, chosen)
    assert p['first_limit'] == 'Rt' and p['limits']['Rt']['w_4ohm'] == pytest.approx(448 / 2, abs=1)
    assert p['parts_allow_w_4ohm'] == 220 and p['rated_w_4ohm'] == 120 and p['inside'] is True
    monkeypatch.setitem(pr.CAT['resistor_20w'], 'watts', 4)
    p = pr.power_rating(x, drv, chosen)
    assert p['first_limit'] == 'Rt' and p['parts_allow_w_4ohm'] == 80 and p['inside'] is False and p['margin'] < 1.0


def test_tolerance_spread(run):
    t = run['out']['tolerance']
    assert t['median'] == pytest.approx(1.94, abs=0.1)
    assert t['max'] < 2.4
