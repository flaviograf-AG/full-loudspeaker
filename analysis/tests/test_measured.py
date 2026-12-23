"""Tests for the manufacturers' measured driver files (2026-12-23): SB Acoustics' SB23CACS45-4 (sb23cacs45_4/) and
SICA's Z002810 coax (sica_z002810/, sica_measured.py), and the minimum phase used for both (phase_tools.py).

Values calibrated by running the code first (2026-12-23), then asserted.
"""
import hashlib, os, re, sys
import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import phase_tools as pt
import xover as xo

SB = os.path.join(HERE, 'sb23cacs45_4')


def sica():
    """sica_measured needs openpyxl to read SICA's workbooks: without it only the SICA tests skip"""
    pytest.importorskip('openpyxl')
    import sica_measured
    return sica_measured


def sb(kind):
    return xo.read_curve(os.path.join(SB, 'SB23CACS45-4.' + kind))


def test_sb_files_are_kept_as_delivered():
    """SOURCES.md records each file's sha256; git must not change their line ends (.gitattributes: -text)."""
    text = open(os.path.join(SB, 'SOURCES.md'), encoding='utf-8').read()
    for kind in ('frd', 'zma'):
        name = 'SB23CACS45-4.' + kind
        want = re.search(r'`%s` \| `([0-9a-f]{64})`' % re.escape(name), text).group(1)
        assert hashlib.sha256(open(os.path.join(SB, name), 'rb').read()).hexdigest() == want


def test_sb_files_match_the_data_sheet():
    """The response: 6823 points, 17.6 Hz - 20 kHz, 90.5 dB from 300 Hz to 1 kHz (sheet: 90 dB at 2.83 V / 1 m); the
    ceramic cone's breakup peaks near 4 and 8.7 kHz. The impedance: 4.4 Hz - 3.3 kHz, peak 51.9 ohm at 33.2 Hz (a new
    unit: the sheet's broken-in Fs is 23 Hz, sb23cacs45_4/SOURCES.md)."""
    f, db, _ = sb('frd')
    assert len(f) == 6823 and f[0] == pytest.approx(17.6) and f[-1] == pytest.approx(20003.9)
    assert db[(f >= 300) & (f <= 1000)].mean() == pytest.approx(90.46, abs=0.05)
    m4, m8 = (f > 3000) & (f < 5000), (f > 7000) & (f < 10000)
    assert f[m4][np.argmax(db[m4])] == pytest.approx(4000, rel=0.05) and db[m4].max() == pytest.approx(97.8, abs=0.1)
    assert f[m8][np.argmax(db[m8])] == pytest.approx(8692, rel=0.02) and db[m8].max() == pytest.approx(100.1, abs=0.1)
    fz, z, _ = sb('zma')
    assert len(fz) == 6820 and fz[0] == pytest.approx(4.4) and fz[-1] == pytest.approx(3334.0)
    assert z.max() == pytest.approx(51.86, abs=0.01) and fz[np.argmax(z)] == pytest.approx(33.2, abs=0.05)


def test_minimum_phase_matches_sbs_measured_response_phase():
    """SB's measured phase is the minimum phase of its magnitude plus a straight delay (its time reference is not the
    driver's): 59.4 us, within 0.6 deg rms (5.4 deg at most, at the low end) from 100 Hz to 5 kHz. So the minimum phase
    stands for the measured one where only a magnitude was sent (SICA's files)."""
    f, db, ph = sb('frd')
    _, mp = pt.on(f, pt.min_phase(f, db, 12, 12))
    sel = (f > 100) & (f < 5000)
    d = np.unwrap(np.radians(ph[sel])) - np.radians(mp[sel])
    a = np.c_[np.ones(sel.sum()), f[sel]]
    c, *_ = np.linalg.lstsq(a, d, rcond=None)
    res = np.degrees(d - a @ c)
    assert -c[1] / (2 * np.pi) * 1e6 == pytest.approx(59.4, abs=1.0)
    assert np.sqrt(np.mean(res ** 2)) < 0.8 and np.abs(res).max() < 6.0


def test_minimum_phase_matches_sbs_measured_impedance_phase():
    """With the lumped model as the tails (as sica_measured.py does): 1.3 deg rms, 2.6 at most, 100 Hz - 3 kHz."""
    f, z, ph = sb('zma')
    p, err = pt.zfit(f, z, 3.7, 33.0)
    assert err < 1.5
    _, mp = pt.on(f, pt.min_phase(f, 20 * np.log10(z), 0, 0, tail=lambda q: 20 * np.log10(np.abs(pt.zmodel(p, q)))))
    s = (f > 100) & (f < 3000)
    assert np.sqrt(np.mean((mp[s] - ph[s]) ** 2)) < 1.6 and np.abs(mp[s] - ph[s]).max() < 3.0


def test_sica_files_are_written_from_the_zip():
    """sica_measured.py's files are what its code gives now (written to 0.01 dB, 0.1 deg)."""
    for part in ('woofer', 'tweeter'):
        frd, zma, _, _ = sica().curves(part)
        for kind, (f, v, ph) in (('frd', frd), ('zma', zma)):
            ff, vv, pp = xo.read_curve(xo.sica_file('Z002810', part, kind))
            assert np.abs(ff - f).max() < 0.006 and np.abs(vv - v).max() < 0.006            # written to 0.01 Hz
            assert np.abs(((pp - ph) + 180) % 360 - 180).max() < 0.06


def test_sica_measured_agrees_with_the_traced_sheet():
    """SICA's measured curves against the ones read off the data sheet: the responses within 0.22 and 0.18 dB rms
    (0.91 and 0.51 dB at worst: the woofer's at its top end), their calculated phases within 1.8 deg (woofer, at 142 Hz)
    and 3.6 deg (tweeter, at its 1.5 kHz resonance, where the two files start their data at 423 and 708 Hz) from 100 Hz
    to 5 kHz; the impedances 4.3 % above and 4.9 % below the traced ones (the sheet's curves are drawn at another
    resolution). xover.sica_file gives the measured files; measured=False the traced ones."""
    assert xo.sica_file('Z002810', 'woofer', 'frd').endswith('Z002810_woofer.frd')
    assert xo.sica_file('Z002810', 'woofer', 'frd', measured=False).endswith('Z002810_woofer_traced.frd')
    assert xo.sica_file('Z004102', 'woofer', 'frd').endswith('Z004102_woofer_traced.frd')     # no measured file sent
    unwrapped = lambda ph: np.degrees(np.unwrap(np.radians(ph)))       # the files keep +-180: unwrap before interpolating
    for part, rms, worst, phase in (('woofer', 0.22, 0.91, 1.83), ('tweeter', 0.18, 0.51, 3.63)):
        fm, vm, pm = xo.read_curve(xo.sica_file('Z002810', part, 'frd'))
        ft, vt, ptr = xo.read_curve(xo.sica_file('Z002810', part, 'frd', measured=False))
        pm, ptr = unwrapped(pm), unwrapped(ptr)
        s = (fm >= max(fm[0], ft[0])) & (fm <= min(fm[-1], ft[-1]))
        d = vm[s] - np.interp(np.log10(fm[s]), np.log10(ft), vt)
        assert np.sqrt(np.mean(d ** 2)) == pytest.approx(rms, abs=0.02) and np.abs(d).max() == pytest.approx(worst, abs=0.02)
        b = s & (fm >= 100) & (fm <= 5000)
        dp = pm[b] - np.interp(np.log10(fm[b]), np.log10(ft), ptr)
        assert np.abs((dp + 180) % 360 - 180).max() == pytest.approx(phase, abs=0.1)
    for part, mean in (('woofer', 4.3), ('tweeter', -4.9)):
        fm, zm, _ = xo.read_curve(xo.sica_file('Z002810', part, 'zma'))
        ft, zt, _ = xo.read_curve(xo.sica_file('Z002810', part, 'zma', measured=False))
        assert 100 * np.mean(zm / np.interp(np.log10(fm), np.log10(ft), zt) - 1) == pytest.approx(mean, abs=0.2)


def test_sica_impedance_fits_the_sheet():
    """The lumped model of SICA's measured impedances: the woofer Re 5.05 ohm, resonance 60 Hz (sheet: 5.1 ohm,
    62 Hz); the tweeter 6.48 ohm at 1511 Hz."""
    for part, re_, fs in (('woofer', 5.05, 60.0), ('tweeter', 6.48, 1511.0)):
        _, _, p, err = sica().curves(part)
        assert p[0] == pytest.approx(re_, abs=0.02) and p[3] == pytest.approx(fs, rel=0.01) and err < 2.1
