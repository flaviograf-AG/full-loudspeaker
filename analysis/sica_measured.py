"""sica_measured.py - SICA's measured curves for the 5.5 C 1.5 CP coax (Z002810), as driver files.

SICA sent four Audio Precision workbooks (the owner's zip, kept as delivered: sica_z002810/rz002810frdandzma.zip;
.xls by name, Office Open XML inside): woofer and tweeter response ("dBr A", the level of the data sheet's curves at
1 W, 1 m in SICA's 8 L vented test box) and both impedances ("V" across the driver, numerically ohm). Magnitude only.

Writes sica_z002810/Z002810_{woofer,tweeter}.{frd,zma} at SICA's own 121 points (no resampling, magnitude as
delivered), inside the band where the data are the driver's: tweeter response from 400 Hz (below about 300 Hz it is the
analyser's 50 dB noise floor), woofer response to 16.8 kHz (its last three points jump by up to 16 dB).
The phase is CALCULATED, not measured: minimum phase (phase_tools.min_phase), tails as sica_trace.py for the responses,
the lumped impedance model for the impedances. The method was checked on SB Acoustics' woofer files, which carry measured
phase: within 0.6 deg rms (response, after a 59 us delay) and 1.3 deg rms (impedance), 100 Hz to 3-5 kHz
(tests/test_measured.py).

Run: python analysis/sica_measured.py
Prior art checked: openpyxl (reads the workbooks); VituixCAD's FRD/ZMA text format; phase as phase_tools.py says."""
import io, os, sys, zipfile
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import phase_tools as pt                                       # noqa: E402

CODE = 'Z002810'
OUT = os.path.join(HERE, 'sica_' + CODE.lower())
ZIP = os.path.join(OUT, 'rz002810frdandzma.zip')
WHAT = {'woofer': 'woofer, SICA 8 L vented, 68 Hz test box, 1 W, 1 m, no filter', 'tweeter': 'tweeter, same box, 1 W, 1 m, no filter'}
BAND = {'woofer': (20.0, 16900.0), 'tweeter': (400.0, 20001.0)}       # Hz, the response data used (see above)
SLOPES = {'woofer': (24, 24), 'tweeter': (12, 12)}                    # tails, dB per octave, as sica_trace.py
ZFIT0 = {'woofer': (5.5, 62.0), 'tweeter': (6.5, 1500.0)}             # start values: Re, resonance (data sheet)
NOTE = ('SICA measured (Audio Precision workbooks %s, in %s). Magnitude as measured; phase CALCULATED (minimum phase), '
        'not measured.')


def workbook(name):
    """(Hz, value) of one of SICA's workbooks, read from the zip"""
    wb = openpyxl.load_workbook(io.BytesIO(zipfile.ZipFile(ZIP).read(name)), read_only=True, data_only=True)
    rows = [r for r in wb.worksheets[0].iter_rows(values_only=True) if r and r[0] is not None][3:]   # 3 header rows
    a = np.array([(float(r[0]), float(r[1])) for r in rows])
    return a[:, 0], a[:, 1]


def curves(part):
    """the part's response (dB) and impedance (ohm), each as (f, magnitude, phase deg) with the calculated phase"""
    f, db = workbook('%s-%s-FR.xls' % (CODE, part.capitalize()))
    sel = (f >= BAND[part][0]) & (f <= BAND[part][1])
    H = pt.min_phase(f[sel], db[sel], *SLOPES[part])
    frd = (f[sel], db[sel], pt.on(f[sel], H)[1])
    fz, z = workbook('%s-%s-IMP.xls' % (CODE, part.capitalize()))
    p, err = pt.zfit(fz, z, *ZFIT0[part])
    Hz = pt.min_phase(fz, 20 * np.log10(z), 0, 0, tail=lambda q: 20 * np.log10(np.abs(pt.zmodel(p, q))))
    zma = (fz, z, pt.on(fz, Hz)[1])
    return frd, zma, p, err


def write(path, what, cols, fmt):
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('* %s\n* %s\n' % (what, NOTE % ('Z002810-*-FR/IMP.xls', os.path.basename(ZIP))))
        fh.write('* Hz  %s  deg\n' % ('dB' if path.endswith('.frd') else 'ohm'))
        for f, m, ph in zip(*cols):
            fh.write(fmt % (f, m, (ph + 180) % 360 - 180))


def main():
    for part in ('woofer', 'tweeter'):
        frd, zma, p, err = curves(part)
        write(os.path.join(OUT, '%s_%s.frd' % (CODE, part)), WHAT[part], frd, '%.2f\t%.2f\t%.1f\n')
        write(os.path.join(OUT, '%s_%s.zma' % (CODE, part)), WHAT[part].split(',')[0] + ', free air', zma, '%.2f\t%.3f\t%.1f\n')
        print('%s: response %d points %.0f-%.0f Hz; impedance model Re %.2f ohm, resonance %.0f Hz (%.1f %% rms)' % (
            part, len(frd[0]), frd[0][0], frd[0][-1], p[0], p[3], err))
    print('written to', OUT)


if __name__ == '__main__':
    main()
