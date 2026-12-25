"""head_gain.py - what the closed head adds to SICA's measured curves (the coax's mid and tweeter), and what the box does to
the woofer, from head_bem.py's boundary-element results.

Run after head_bem.py (its results are in git):  python analysis/head_gain.py
Writes analysis/head_gain.json (read by system.py) and charts/20_head_gain.png.

The method is the sibling project's waveguide_gain.py (TL v2, the owner's, MIT). A cone that moves as one piece sends more
sound sideways at the top of its range than SICA measured on the real driver, and that sideways sound is what reaches the
head's edge. How the single rings of this cone move nobody has measured, so the driver is described in eight ways: in each
of the two likely test boxes, once as one piece and three times with the six rings weighted, in size and in time, until the
sound in the box is about as narrow as SICA measured it (sica_z002810/polar.json), held more or less close to one piece.
The same weights then drive the rings in the head. From 600 Hz (mid) and 1.2 kHz (tweeter) up; below that the cone does
move as one piece. The result is the mean of the eight, with their range beside it.

What system.py takes (ratio_db, ratio_later_deg): the head at an angle against the box at the same angle, so that SICA's own
polar plot (polar_gain) stays as measured and the head only adds what it changes. Up to 1.05 kHz the head stands on the
woofer box (head_box: the box's front carries on below the head as a baffle); from there to 1.35 kHz that case fades out
into the head alone, which is computed up to 8 kHz. Above 8 kHz: 0 dB (the driver beams, the edge gets hardly any sound).
The woofer: the box with the head on it against the same piston in an endless wall (box_step_db, box_step_later_deg),
replacing the one-pole baffle step.

Prior art checked: the equivalent-source method (a set of simple sources fitted to a measurement), standard in acoustics,
as TL v2 used it; scipy's least squares does the fitting. Importing a measured source into ABEC / AKABAK does the same.
"""
import json
import os

import numpy as np
from scipy.optimize import least_squares
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, 'head_bem', 'head_bem.json')))
POL = json.load(open(os.path.join(HERE, 'sica_z002810', 'polar.json'), encoding='utf-8'))
OUT, CHART = os.path.join(HERE, 'head_gain.json'), os.path.join(HERE, 'charts', '20_head_gain.png')
C = 343.0
ANG, DIRS = np.array(B['angles_deg']), B['dirs']
NA, N = len(ANG), len(B['ring_radii_mm'])
cpx = lambda d: np.array(d['re']) + 1j * np.array(d['im'])
CASES = {k: dict(f=np.array(v['freq_hz'], float), p=cpx(v['p'])) for k, v in B['result'].items()}
FQ = CASES['head']['f']
BOXES = ('sica_a', 'sica_b')
for b in BOXES:
    assert np.allclose(CASES[b]['f'], FQ), b
pts = lambda p, d: p[..., DIRS.index(d) * NA:(DIRS.index(d) + 1) * NA]       # the points of one direction
HOLDS = ('one piece', 6.0, 12.0, 20.0)
# m, the middle of each ring behind the flange front (bem_skin.DRIVER_FRONT, frame.json driver_front_rh): dome, four cone
# rings, surround
DEPTH = np.array([11.7, 14.0, 11.4, 8.8, 6.3, 2.7]) / 1000
FIT = {'woofer': 600.0, 'tweeter': 1200.0}
SEEN = ANG <= 75
W_ERR = np.where(ANG <= 45, 1.0, 0.5)[SEEN]
BOX_FADE = (1050.0, 1350.0)                                   # head_box -> head alone, for the mid
TOP = [10000.0, 12500.0, 16000.0, 20000.0]                    # above the computed range: 0 dB
db = lambda z: 20 * np.log10(np.abs(z) + 1e-12)


def target(who, fq):
    """SICA's polar plot at ANG (dB against on axis, the mean of both sides), interpolated on log f, held beyond its ends"""
    p = POL[who]
    lev = np.array([np.interp(ANG, POL['angle_deg'], p['db'][str(h)]) for h in p['hz']])
    return np.array([np.interp(np.log(fq), np.log(p['hz']), lev[:, j]) for j in range(NA)])


def start(who, fq, lag):
    """mid: the whole cone, the movement running outwards and arriving later there (lag 1 = all rings in step at the front
    plane); tweeter: the dome"""
    if who == 'tweeter':
        return np.eye(N)[0].astype(complex)
    w = np.exp(2j * np.pi * fq * lag * (DEPTH[1] - DEPTH) / C)
    w[0] = 0.0                                                # the mid is the cone and surround; the dome is the tweeter
    return w


def weights(who, i, box, hold):
    """complex weights of the rings that give SICA's measured beam in this box; hold: how strongly they are kept near the start"""
    fq = FQ[i]; p = pts(CASES[box]['p'][i], 'side')
    if fq < FIT[who]:
        return start(who, fq, 0.0), 0.0
    t = target(who, fq)
    if hold == 'one piece':
        y = db(start(who, fq, 0.0) @ p)
        return start(who, fq, 0.0), float(np.sqrt(np.mean((y - y[0] - t)[SEEN] ** 2)))
    best = None
    free = np.arange(N) if who == 'tweeter' else np.arange(1, N)
    for lag in ((0.0, 0.5, 1.0) if who == 'woofer' else (0.0,)):
        w0 = start(who, fq, lag)

        def miss(x):
            w = np.zeros(N, complex); w[free] = x[:len(free)] + 1j * x[len(free):]
            y = db(w @ p)
            return np.concatenate(((y - y[0] - t)[SEEN] * W_ERR, hold * (x - np.concatenate((w0[free].real, w0[free].imag)))))
        s = least_squares(miss, np.concatenate((w0[free].real, w0[free].imag)))
        if best is None or s.cost < best[0].cost:
            best = (s, free)
    s, free = best
    w = np.zeros(N, complex); w[free] = s.x[:len(free)] + 1j * s.x[len(free):]
    y = db(w @ p)
    return w, float(np.sqrt(np.mean((y - y[0] - t)[SEEN] ** 2)))


def log_ratio(num, den):
    """log of num / den along frequency (axis 0), the phase unwrapped and started within one turn of zero"""
    g = np.log(num / den)
    g.imag = np.unwrap(g.imag, axis=0)
    g.imag -= 2 * np.pi * np.round(g.imag[0] / 2 / np.pi)
    return g


HB_AT = {int(np.argmin(np.abs(FQ - fq))): j for j, fq in enumerate(CASES['head_box']['f']) if np.min(np.abs(FQ - fq)) < 1}


def box_effect(w, i):
    """the mid in the head standing on the box against the head alone at FQ[i], with the same ring weights: [direction][angle];
    None above the box case's range"""
    j = HB_AT.get(i)
    if j is None:
        return None
    p = CASES['head_box']['p'][j]
    return np.array([(w @ pts(p[:N], d)) / (w @ pts(CASES['head']['p'][i], d)) for d in DIRS])


def main():
    """run the fit over the eight descriptions; write head_gain.json and chart 20"""
    res = {}
    for who in ('woofer', 'tweeter'):
        errs, runs, ratios, allw = [], [], [], []
        for box in BOXES:
            for hold in HOLDS:
                W = [weights(who, i, box, hold) for i in range(len(FQ))]; errs.append([e for _, e in W]); allw.append(W)
                head = np.array([[W[i][0] @ pts(CASES['head']['p'][i], d) for d in DIRS] for i in range(len(FQ))])     # f, dir, angle
                bx = np.array([W[i][0] @ pts(CASES[box]['p'][i], 'side') for i in range(len(FQ))])                       # f, angle
                ratio = head / bx[:, None, :]
                if who == 'woofer':
                    for i in range(len(FQ)):
                        e = box_effect(W[i][0], i)
                        if e is not None:
                            k = np.clip((BOX_FADE[1] - FQ[i]) / (BOX_FADE[1] - BOX_FADE[0]), 0.0, 1.0)
                            ratio[i] = ratio[i] * np.exp(k * np.log(e))
                runs.append(log_ratio(head, np.broadcast_to(bx[:, None, :1], head.shape)))
                ratios.append(log_ratio(ratio, np.ones_like(ratio)))
        runs, ratios = np.array(runs), np.array(ratios)                 # description, f, dir, angle
        lev_r = ratios.real * 20 / np.log(10); lev_g = runs.real * 20 / np.log(10)
        fit = [e for k, e in enumerate(errs) if k % len(HOLDS)]
        d = lambda arr, j: {int(a): np.round(arr[:, j, n], 2).tolist() for n, a in enumerate(ANG)}
        pad = lambda v: v + [0.0] * len(TOP)
        res[who] = dict(
            freq_hz=FQ.tolist() + TOP,
            ratio_db={dr: {int(a): pad(np.round(lev_r.mean(0)[:, j, n], 2).tolist()) for n, a in enumerate(ANG)} for j, dr in enumerate(DIRS)},
            ratio_later_deg={dr: {int(a): pad(np.round(np.degrees(ratios.imag.mean(0)[:, j, n]), 1).tolist()) for n, a in enumerate(ANG)}
                             for j, dr in enumerate(DIRS)},
            ratio_spread_db={int(a): np.round(np.ptp(lev_r[:, :, 0, n], axis=0), 2).tolist() for n, a in enumerate(ANG) if a in (0, 15, 30, 45, 60)},
            gain_db_side={int(a): np.round(lev_g.mean(0)[:, 0, n], 2).tolist() for n, a in enumerate(ANG) if a <= 60},
            beam_fit_rms_db=np.round(np.mean(fit, 0), 2).tolist(), beam_off_rms_db_one_piece=np.round(np.mean(errs[::len(HOLDS)], 0), 2).tolist())
        print('\n' + who, 'head over SICA\'s box at the same angle (side), dB; the eight descriptions\' range at 0 deg')
        print('   Hz       ', ' '.join('%5d' % f for f in FQ))
        for a in (0, 15, 30, 45, 60):
            print('   %2d deg   ' % a, ' '.join('%5.1f' % v for v in res[who]['ratio_db']['side'][a][:len(FQ)]))
        print('   range 0  ', ' '.join('%5.1f' % v for v in res[who]['ratio_spread_db'][0]))
        print('   fit rms  ', ' '.join('%5.2f' % v for v in res[who]['beam_fit_rms_db']))

    # the woofer: the box with the head on it against the piston in an endless wall
    hb = B['result']['head_box']
    fw = np.array(hb['freq_hz'], float)
    pw, wall = cpx(hb['p'])[:, N, :], cpx(hb['woofer_in_wall'])
    g = log_ratio(pw, wall)
    res['woofer_box'] = dict(freq_hz=fw.tolist(),
                             box_step_db={dr: {int(a): np.round(g.real[:, j * NA + n] * 20 / np.log(10), 2).tolist() for n, a in enumerate(ANG)} for j, dr in enumerate(DIRS)},
                             box_step_later_deg={dr: {int(a): np.round(np.degrees(g.imag[:, j * NA + n]), 1).tolist() for n, a in enumerate(ANG)} for j, dr in enumerate(DIRS)})
    print('\nwoofer: box and head against an endless wall, on the coax axis at 3 m, dB')
    print('   Hz       ', ' '.join('%5d' % f for f in fw))
    print('   0 deg    ', ' '.join('%5.1f' % v for v in res['woofer_box']['box_step_db']['side'][0]))

    json.dump(dict(note=('ratio_db[dir][angle]: the head (mid: on the woofer box up to 1.05 kHz, fading to the head alone by 1.35 kHz) '
                         'against SICA\'s test box at the same angle, in dB, the mean of eight descriptions of the driver; ratio_later_deg: '
                         'its phase, positive = later; ratio_spread_db: the eight\'s range (side). gain_db_side: the head at an angle against '
                         'the box on axis (TL v2\'s measure). woofer_box: the woofer on the box with the head, against the same piston in an '
                         'endless wall, at 3 m round the coax\'s axis. "woofer" is the coax\'s mid (SICA\'s word)'),
                   source='analysis/head_bem/head_bem.json (head_bem.py), fitted by head_gain.py', angles_deg=ANG.tolist(), dirs=DIRS, **res),
              open(OUT, 'w'), indent=1)

    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
    for a, who in zip(ax[:2], ('woofer', 'tweeter')):
        f = np.array(res[who]['freq_hz'][:len(FQ)]); m = f >= (150 if who == 'woofer' else 1000)
        for k, c, w in ((0, '#f2a600', 2.2), (15, '#257de0', 1.8), (30, '#00b894', 1.6), (60, '#9c9c9c', 1.4)):
            a.plot(f[m], np.array(res[who]['ratio_db']['side'][k][:len(FQ)])[m], color=c, lw=w, label='%d° to the side' % k if k else 'on axis')
        a.plot(f[m], np.array(res[who]['ratio_db']['down'][15][:len(FQ)])[m], color='#257de0', lw=1.2, ls=(0, (4, 2)), label='15° below')
        a.set_title(('mid' if who == 'woofer' else 'tweeter').capitalize() + ': the head against SICA\'s test box', loc='left', fontsize=11)
        a.set_xscale('log'); a.set_ylim(-6, 6)
    for k, c in ((0, '#f2a600'), (30, '#00b894'), (60, '#9c9c9c')):
        ax[2].plot(fw, res['woofer_box']['box_step_db']['side'][k], color=c, lw=2, label='%d° to the side' % k if k else 'on axis')
    S_ = 2j * np.pi * fw; w0 = 2 * np.pi * 115.0 / 0.26
    ax[2].plot(fw, 20 * np.log10(np.abs((S_ / w0 + 0.5) / (S_ / w0 + 1))), color='#444444', lw=1.2, ls=(0, (1, 1.6)), label='the one-pole estimate it replaces')
    ax[2].set_title('Woofer: the box and head against an endless wall', loc='left', fontsize=11); ax[2].set_xscale('log'); ax[2].set_ylim(-9, 4)
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter
    for a in ax:
        a.axhline(0, color='#bbbbbb', lw=1); a.grid(color='#eeeeee'); a.set_xlabel('frequency (Hz)'); a.legend(frameon=False, fontsize=8)
        a.xaxis.set_major_locator(FixedLocator([50, 100, 200, 500, 1000, 2000, 5000, 10000]))
        a.xaxis.set_major_formatter(FuncFormatter(lambda v, _: '%dk' % (v / 1000) if v >= 1000 else '%d' % v))
        a.xaxis.set_minor_formatter(NullFormatter())
        for s in ('top', 'right'):
            a.spines[s].set_visible(False)
    ax[0].set_ylabel('dB'); fig.tight_layout(); fig.savefig(CHART, dpi=110)
    print('written', os.path.relpath(OUT, HERE), os.path.relpath(CHART, HERE))


if __name__ == '__main__':
    main()
