"""Read SICA's published curves for a coax straight out of its data sheet PDF.

Forked from printed-transmission-line-speaker/analysis/sica_trace.py @ 431b356 (MIT), for the owner's coax, the SICA
5.5 C 1.5 CP (Z002810); the model's code, its test box and its resonances come from MODELS below.

The plots in SICA's 2023 sheet are vector graphics, so the curves are read as numbers (no tracing by eye):
page 1  woofer and tweeter response without filter (SICA's vented test box, 1 W, 1 m) and both impedance curves;
page 2  the polar plots (dated 21/03/2019): tweeter at 1, 2, 4, 8 and 16 kHz, woofer at 200 and 400 Hz, 800 Hz, 1.6 and
        3.2 kHz, level against angle, 0 dB on axis, rings 6 dB apart -> polar.json (2026-12-24);
page 3  SICA's passive crossover for the coax: filtered woofer, filtered tweeter and their sum.

Run:  python analysis/sica_trace.py Z002810 [path to the PDF]
Writes analysis/sica_<code>/: curves.json, polar.json and four stand-in driver files (<code>_*_traced.frd, *_traced.zma) for
VituixCAD until SICA sends real ones. Their phase is CALCULATED, not measured: minimum phase for the responses
(cepstrum method, as VituixCAD and REW do for traced curves), a fitted lumped model for the impedances.
Prior art checked: VituixCAD "SPL Trace" and WebPlotDigitizer (the usual tools; both trace a picture by hand,
not needed here because the PDF holds the paths); PyMuPDF `Page.get_drawings()` used to read them.
Needs: pymupdf, numpy, scipy (least-squares fit of the impedance model); phase_tools.py beside it."""
import json, os, sys
import numpy as np
import pymupdf

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = {   # from the sheet: page dates, SICA's test box (page 1), its own crossover (page 3), fs and Re of both parts
    'Z002810': dict(sheet='5.5 C 1.5 CP', dates='14/12/23 (driver) and 27/06/2023 (crossover ZC02810)', box='8 L vented, 68 Hz',
                    xover='ZC02810', fs_w=62.0, re_w=5.1, fs_t=1500.0, re_t=6.0, pdf='Sica_Z002810_2023.pdf'),
}
CODE = sys.argv[1] if len(sys.argv) > 1 else 'Z002810'
M = MODELS[CODE]
PDF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, 'datasheets', M['pdf'])
OUT = os.path.join(REPO, 'analysis', 'sica_' + CODE.lower())
GRID_HZ = [20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000,
           2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000, 20000]


def plot(page, box):
    """Grid lines and curves of the plot inside box (x0, y0, x1, y1)."""
    xs, ys, curves = set(), set(), []
    for d in page.get_drawings():
        lines = [it for it in d['items'] if it[0] == 'l']
        if not lines or not (box[0] <= lines[0][1].x <= box[2] and box[1] <= lines[0][1].y <= box[3]):
            continue
        if len(lines) >= 40 and d['rect'].width > 60:                       # a curve (the small logo has 48 short lines)
            pts = [(lines[0][1].x, lines[0][1].y)] + [(it[2].x, it[2].y) for it in lines]
            curves.append(dict(xy=np.array(pts), width=d['width'], orange=d['color'][0] > 0.5 and d['color'][2] < 0.4))
            continue
        for it in lines:
            p, q = it[1], it[2]
            if abs(p.x - q.x) < 0.05 and abs(p.y - q.y) > 30: xs.add(round(p.x, 1))
            if abs(p.y - q.y) < 0.05 and abs(p.x - q.x) > 60: ys.add(round(p.y, 1))
    xs, ys = sorted(xs), sorted(ys)
    xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 0.5]     # the right frame is drawn twice
    if len(xs) != len(GRID_HZ) or len(ys) != 61:
        raise SystemExit('unexpected grid: %d vertical, %d horizontal lines (expected %d and 61)' % (len(xs), len(ys), len(GRID_HZ)))
    return xs, ys, curves


def read(page, box):
    xs, ys, curves = plot(page, box)
    y60, y120 = ys[-1], ys[0]                                               # 60 dB at the bottom, 120 dB at the top, 1 dB per line
    out = []
    for c in curves:
        fq = 10 ** np.interp(c['xy'][:, 0], xs, np.log10(GRID_HZ))
        db = 60 + (y60 - c['xy'][:, 1]) * 60.0 / (y60 - y120)
        # the impedance axis shares the frame: logarithmic, 500 ohm at the top, 10 ohm 82.4/111.94 of the way down
        ohm = 500.0 * 10 ** (-(c['xy'][:, 1] - y120) / (y60 - y120) * 111.94 / 48.5)
        o = np.argsort(fq)
        out.append(dict(c, f=fq[o], db=db[o], ohm=ohm[o]))
    return out


doc = pymupdf.open(PDF)
p1 = read(doc[0], (320, 410, 565, 535))
p3 = read(doc[2], (135, 600, 445, 760))
pick = lambda cs, orange, thick: [c for c in cs if c['orange'] == orange and (c['width'] > 1.0) == thick]
C = {'woofer_spl': pick(p1, False, True)[0], 'tweeter_spl': pick(p1, False, False)[0],
     'woofer_z': pick(p1, True, True)[0], 'tweeter_z': pick(p1, True, False)[0]}
thin3 = sorted(pick(p3, False, False), key=lambda c: c['f'][0])            # the filtered woofer starts at the left edge
C.update({'sys_sum': pick(p3, False, True)[0], 'sys_woofer': thin3[0], 'sys_tweeter': thin3[1]})
curves = {k: [list(map(float, v['f'])), list(map(float, v['ohm' if k.endswith('_z') else 'db']))] for k, v in C.items()}
os.makedirs(OUT, exist_ok=True)
json.dump(dict(source='SICA data sheet %s %s, pages dated %s' % (CODE, M['sheet'], M['dates']),
               units='Hz; dB SPL at 1 W, 1 m for *_spl and sys_*; ohm for *_z. Values of 60.0 dB are the plot floor, not data.',
               curves=curves), open(os.path.join(OUT, 'curves.json'), 'w'), indent=0)

# ---------- page 2: the polar plots, read as numbers
# Each plot is a circle of rings 6 dB apart (+6 outside to -36 at the centre, 0 dB = on axis) and five closed curves,
# one per frequency, a point every 5 degrees, 0 degrees at the top. The colours are the legend's: SICA lists red, black,
# purple, green and blue from the highest frequency down.
POLAR_COLOURS = ((0.83, 0.17, 0.17), (0.0, 0.0, 0.0), (0.67, 0.33, 0.66), (0.33, 0.67, 0.34), (0.18, 0.17, 0.83))
POLAR_HZ = {'tweeter': (16000, 8000, 4000, 2000, 1000), 'woofer': (3200, 1600, 800, 400, 200)}
POLAR_ANGLES = list(range(0, 181, 5))


def polar_plots(page):
    """{centre: [ring radii]} of the page's polar plots (grey circles drawn as Bezier curves) and their curves."""
    rings, curves = {}, []
    for d in page.get_drawings():
        kinds = [it[0] for it in d['items']]
        r = d['rect']
        if kinds.count('c') >= 4 and abs(r.width - r.height) < 1 and r.width > 10:
            rings.setdefault((round((r.x0 + r.x1) / 2, 1), round((r.y0 + r.y1) / 2, 1)), set()).add(round(r.width / 2, 2))
        col = tuple(round(v, 2) for v in d['color']) if d.get('color') else None
        if col in POLAR_COLOURS and kinds.count('l') >= 60:
            lines = [it for it in d['items'] if it[0] == 'l']
            curves.append(dict(colour=col, xy=np.array([(lines[0][1].x, lines[0][1].y)] + [(it[2].x, it[2].y) for it in lines])))
    return {c: sorted(v) for c, v in rings.items() if len(v) == 7}, curves


page2 = doc[1]
tw_title = [b[1] for b in page2.get_text('blocks') if 'TW polar diagram' in b[4] and b[0] > 300]   # the round tweeter plot's title (the woofer's is a picture)
rings2, curves2 = polar_plots(page2)
if len(rings2) != 2 or len(curves2) != 10 or len(tw_title) != 1:
    raise SystemExit('unexpected page 2: %d polar plots, %d curves, %d tweeter titles (expected 2, 10, 1)' % (len(rings2), len(curves2), len(tw_title)))
tw_centre = min(rings2, key=lambda c: c[1] - tw_title[0] if c[1] > tw_title[0] else 1e9)   # the plot right below that title
POLAR = dict(source='SICA data sheet %s %s, page 2 (polar plots dated 21/03/2019, SICA\'s test conditions)' % (CODE, M['sheet']),
             units='dB relative to on axis; angle in degrees from the axis, the mean of both sides', angle_deg=POLAR_ANGLES)
for (cx, cy), radii in sorted(rings2.items(), key=lambda kv: kv[0][1]):
    part = 'tweeter' if (cx, cy) == tw_centre else 'woofer'
    k, r0 = np.polyfit(np.arange(-30, 7, 6), radii, 1)         # radius against dB, rings -30 ... +6 (the centre dot is not a ring)
    fit_mm = max(abs(np.polyval([k, r0], np.arange(-30, 7, 6)) - radii))
    mine = [c for c in curves2 if np.hypot(*(c['xy'].mean(0) - (cx, cy))) < 60]
    out = {}
    for c in mine:
        hz = POLAR_HZ[part][POLAR_COLOURS.index(c['colour'])]
        dx, dy = c['xy'][:, 0] - cx, cy - c['xy'][:, 1]
        ang = np.degrees(np.arctan2(-dx, dy))                     # 0 at the top, positive to the left (SICA's +30 is upper left)
        db = (np.hypot(dx, dy) - r0) / k
        sides = []
        for sgn in (1, -1):
            a = sgn * ang
            o = np.argsort(a)
            a, d = np.concatenate([a[o] - 360, a[o], a[o] + 360]), np.tile(db[o], 3)
            sides.append(np.interp(POLAR_ANGLES, a, d))
        on = [float(np.interp(0.0, np.sort(ang), db[np.argsort(ang)]))]
        out[str(hz)] = [round(float(v), 2) for v in (sides[0] + sides[1]) / 2 - on[0]]
        print('polar %-7s %5d Hz: on axis %+.1f dB before normalising, sides differ by up to %.1f dB within 60 deg; 30/60/90 deg: %s'
              % (part, hz, on[0], max(abs(sides[0] - sides[1])[:13]),
                 ' '.join('%+.1f' % out[str(hz)][POLAR_ANGLES.index(q)] for q in (30, 60, 90))))
    print('polar %s: rings fit a straight scale within %.2f pt' % (part, fit_mm))
    POLAR[part] = dict(hz=sorted(int(h) for h in out), db={h: out[h] for h in sorted(out, key=int)})
json.dump(POLAR, open(os.path.join(OUT, 'polar.json'), 'w'), indent=0)

# ---------- checks against the sheet's own table, and the stand-in driver files
fw, zw = map(np.array, curves['woofer_z']); ft, zt = map(np.array, curves['tweeter_z'])
print('woofer impedance peak %.1f ohm at %.1f Hz (sheet: fs %.1f Hz); lowest above it %.2f ohm (sheet: Re %.1f)'
      % (zw.max(), fw[zw.argmax()], M['fs_w'], zw[fw > 80].min(), M['re_w']))
m = (ft > 800) & (ft < 3000)
print('tweeter impedance peak %.1f ohm at %.0f Hz (sheet: fs %.0f Hz); lowest %.2f ohm (sheet: Re %.1f)'
      % (zt[m].max(), ft[m][zt[m].argmax()], M['fs_t'], zt.min(), M['re_t']))
for k in ('woofer_spl', 'tweeter_spl', 'sys_sum'):
    fq, v = map(np.array, curves[k])
    print('%-12s' % k, ' '.join('%d: %.1f' % (q, np.interp(np.log10(q), np.log10(fq), v)) for q in (100, 300, 1000, 2000, 3000, 5000, 10000, 15000) if fq[0] <= q <= fq[-1]))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase_tools import FL as fl, min_phase, zmodel, zfit     # noqa: E402 (moved there on 2026-12-23, shared with sica_measured.py)


def minphase(name, lo_slope, hi_slope):
    """Complex response on fl: published magnitude (above the plot's 60 dB floor), tails continued at fixed dB/octave,
    minimum phase."""
    fq, v = map(np.array, curves[name]); keep = v > 60.6
    return min_phase(fq[keep], v[keep], lo_slope, hi_slope)


fo = np.logspace(np.log10(20), np.log10(20000), 400)
NOTE = 'traced from the vector curves of SICA data sheet %s (2023). Phase is CALCULATED, not measured.' % CODE
for name, key, lo, hi, slopes, what in (('woofer', 'woofer_spl', 30, 19500, (24, 24), 'woofer, SICA %s test box, 1 W, 1 m, no filter' % M['box']),
                                        ('tweeter', 'tweeter_spl', 700, 19500, (12, 12), 'tweeter, same box, 1 W, 1 m, no filter')):
    H = minphase(key, *slopes); sel = (fo >= lo) & (fo <= hi)
    mag = np.interp(fo[sel], fl, 20 * np.log10(np.abs(H))); ph = np.degrees(np.interp(fo[sel], fl, np.unwrap(np.angle(H))))
    with open(os.path.join(OUT, '%s_%s_traced.frd' % (CODE, name)), 'w') as fh:
        fh.write('* %s\n* %s Minimum phase from the magnitude.\n* Hz  dB  deg\n' % (what, NOTE))
        for a, b, c in zip(fo[sel], mag, (ph + 180) % 360 - 180): fh.write('%.2f\t%.2f\t%.1f\n' % (a, b, c))
for name, fq, z, re0, fs0, what in (('woofer', fw, zw, M['re_w'] + 0.4, M['fs_w'], 'woofer, free air'),
                                    ('tweeter', ft, zt, M['re_t'] + 0.5, M['fs_t'], 'tweeter')):
    p, err = zfit(fq, z, re0, fs0); sel = (fo >= fq.min()) & (fo <= fq.max())
    print('%s impedance model: Re %.2f ohm, resonance %.0f Hz, fit within %.1f%% rms' % (name, p[0], p[3], err))
    with open(os.path.join(OUT, '%s_%s_traced.zma' % (CODE, name)), 'w') as fh:
        fh.write('* %s\n* %s Phase from a fitted lumped model.\n* Hz  ohm  deg\n' % (what, NOTE))
        for a, b, c in zip(fo[sel], np.interp(np.log10(fo[sel]), np.log10(fq), z), np.degrees(np.angle(zmodel(p, fo[sel])))): fh.write('%.2f\t%.3f\t%.1f\n' % (a, b, c))
print('written to', OUT)
