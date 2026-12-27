"""sb23mfcl45_trace.py - SB Acoustics SB23MFCL45-4: the on-axis response and the impedance read off the data sheet's chart.

SB publishes no measured files (.frd, .zma) for this woofer (its product page looked at 2026-12-27; it has them for the
SB23CACS45-4), so the curves are traced from the chart image in datasheets/SB23MFCL45-4_sbacoustics.pdf (REV.5,
04.05.2026). Magnitudes only: the phase is calculated where it is needed (phase_tools). When SB's files or a measurement
exist, they replace these.

Prior art checked: WebPlotDigitizer (manual, in a browser: not reproducible from the repository); sica_trace.py (vector
paths: this sheet's chart is a picture). So: PyMuPDF for the picture and a few lines of numpy that follow the blue line.

Run: python analysis/sb23mfcl45_trace.py  -> analysis/sb23mfcl45_4/SB23MFCL45-4_traced.frd and .zma
"""
import os

import numpy as np
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, '..', 'datasheets', 'SB23MFCL45-4_sbacoustics.pdf')
OUT = os.path.join(HERE, 'sb23mfcl45_4')
HEAD = '* read off the chart in datasheets/SB23MFCL45-4_sbacoustics.pdf by sb23mfcl45_trace.py: magnitude only, phase 0 = not given'


def picture():
    """the chart's image as the sheet holds it (RGB, integers)"""
    doc = pymupdf.open(PDF)
    ref = max(doc[0].get_images(full=True), key=lambda i: i[2])[0]
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(doc, ref))
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).astype(int)


def centres(on, gap=2):
    """the middles of the runs of True in a line of pixels"""
    k = np.where(on)[0]
    return [(r[0] + r[-1]) / 2 for r in np.split(k, np.where(np.diff(k) > gap)[0] + 1)] if len(k) else []


def axes(im):
    """the chart's scales from its own grid: (slope, start) of log10(f) over x, fitted through the lines that lie at 30 to
    90, 100 to 900 Hz and so on, and of dB over y through the 5 dB lines; the right-hand scale runs 3 to 83 ohm over the
    same 40 to 100 dB"""
    grid = (im.min(axis=2) >= 95) & (im.max(axis=2) <= 175)
    h, w = grid.shape
    cols = np.array(centres(grid.mean(axis=0) > 0.5))
    rows = np.array(centres(grid.mean(axis=1) > 0.5))
    assert len(rows) == 11, 'the 95 to 45 dB lines, found at %s' % rows
    known = np.log10([k * d for d in (10, 100, 1000, 10000) for k in range(1, 10) if 20 < k * d < 20000])
    guess = (cols - cols[0]) / (w - 1 - cols[0]) * (3.0) + np.log10(20)          # the first line: 20 Hz
    pair = [(x, known[np.argmin(abs(known - g))]) for x, g in zip(cols, guess) if abs(known - g).min() < 0.012]
    assert len(pair) >= 18, 'grid lines matched: %d of %d' % (len(pair), len(cols))
    lx, off = zip(*pair)
    fit_x, fit_y = np.polyfit(lx, off, 1), np.polyfit(rows, np.arange(95, 40, -5), 1)
    assert np.abs(np.polyval(fit_x, lx) - off).max() < 0.006 and np.abs(np.polyval(fit_y, rows) - np.arange(95, 40, -5)).max() < 0.15
    return fit_x, fit_y


def trace():
    im = picture()
    fit_x, fit_y = axes(im)
    fx, db = lambda x: 10 ** np.polyval(fit_x, x), lambda y: np.polyval(fit_y, y)
    ohm = lambda y: 3 + (db(y) - 40) * 80 / 60
    blue = (im[..., 0] < 40) & (im[..., 1] < 40) & (im[..., 2] > 90)
    top, bot = 9, im.shape[0] - 6                                     # inside the frame
    frd, zma, last = [], [], None
    for x in range(8, im.shape[1] - 4):
        ys = [top + q for q in centres(blue[top:bot, x])]
        if not ys:
            continue
        f = fx(x)
        if 60 < f < 5000:                                            # below 5 kHz the impedance is the lower line
            zma.append((f, ohm(max(ys))))
        if 45 < f < 6000:                                            # the response, the upper one, followed by its last point; near
            #                                                          7 kHz it falls through the rising impedance line: it ends before
            y = min(ys) if last is None else min(ys, key=lambda q: abs(q - last))
            if last is None or abs(y - last) < 20:
                last = y
                frd.append((f, db(y)))
    return np.array(frd), np.array(zma)


def main():
    frd, zma = trace()
    frd[:, 1] = np.convolve(np.pad(frd[:, 1], 2, 'edge'), np.ones(5) / 5, 'valid')      # over the pixels' steps
    os.makedirs(OUT, exist_ok=True)
    for a, ext, unit in ((frd, 'frd', 'Hz dB(2.83 V, 1 m) deg'), (zma, 'zma', 'Hz ohm deg')):
        with open(os.path.join(OUT, 'SB23MFCL45-4_traced.' + ext), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write('%s\n* %s\n' % (HEAD, unit))
            fh.writelines('%.2f %.3f 0\n' % tuple(p) for p in a)
    return frd, zma


if __name__ == '__main__':
    for a in main():
        print(len(a), [(q, round(float(np.interp(q, a[:, 0], a[:, 1])), 2)) for q in (100, 200, 500, 1000, 2000, 4000)])
