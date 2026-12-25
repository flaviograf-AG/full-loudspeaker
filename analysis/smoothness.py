"""smoothness.py - how smoothly the coax (mid and tweeter through the crossover) sounds in the head, and the gate that holds the
built Q head to the 2026-12-24 study's bar (spec 2026-12-24-q-head-design.md, section 9).

Ported unchanged in method from the study's scratch rim_study/rim_box_eval.py and rim_system.py (the scorer that chose Q):
  - each ring weighting of head_gain.py's eight descriptions of the cone (two SICA test boxes x four holds) drives the rings,
    the mid and the tweeter added in power through a 4th-order Linkwitz-Riley pair at 3.1 kHz (an LR4 pair adds flat in power;
    the drivers' relative phase is not known from SICA's polars), levels averaged in dB over the eight;
  - each driver levelled to its own 0-30 degree window (the crossover is refitted to the head and brings each window onto its
    target), so what is scored is what a passive network cannot follow:
      window  the head's effect on the 0-30 degree window (head over SICA's box) less a parabola in log f,
      spread  the directivity (the window against the front half, 0-90 degrees, standing in for power) less its straight trend,
      off     the 15/30/45/60 degree curves against the window, each less its straight trend, averaged;
  - each a weighted RMS in dB over the frequencies given (the study: 450 Hz - 4.5 kHz), 1-4 kHz counted twice; total = the sum.
Lower is smoother. SICA's own box scores 0.49 sideways (the bare coax), the study's Q 0.79 alone.

The gate (check): the built head on the box (head_bem.py, case head_box_mh) scored in each direction (side; up and down, the box
being below) against the study's S180 on the box (q_bar.json, the bar: 1.10, 1.03, 1.52), each within 0.2; and the woofer's box
step (case head_box: the woofer on the box against the same piston in an endless wall) within 0.5 dB of the study's Q_boxW at
the two points the study compared, on the axis and 30 degrees down, at every frequency (60 Hz - 1.35 kHz). system.py uses the
step on the axis.

Run (after head_bem.py head head_box head_box_mh):  python -I -B analysis/smoothness.py --check
Writes analysis/head_bem/q_check.json; exits 1 when the check fails.

Prior art checked: the 2026-12-24 study's scorer (ported), itself built on CTA-2034-A (listening window, directivity index as the
window against power) and Toole / Olive (preference follows a smooth listening window and a smoothly changing directivity
index); no outside smoothness metric fits the owner's weighting of 1-4 kHz.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import head_gain as hg                    # noqa: E402  (the eight descriptions' ring weights; import writes nothing)

BEM, BAR = os.path.join(HERE, 'head_bem', 'head_bem.json'), os.path.join(HERE, 'head_bem', 'q_bar.json')
ANGLES = tuple(int(a) for a in hg.ANG)    # degrees from the axis, each direction (head_bem.ANGLES)
DIRS = ('side', 'up', 'down')
FC = 3100.0                               # Hz, the crossover
OFF_AT = (15, 30, 45, 60)                 # degrees: the off-axis curves scored
DOUBLE = (1000.0, 4000.0)                 # Hz: counted twice
BAR_TOL, STEP_TOL_DB = 0.2, 0.5           # the pass (spec section 9)
STEP_AT = (('side', 0), ('down', 30))     # the box step's points compared (the study's rim_box_eval.step)
lp = lambda f: 1.0 / (1.0 + (f / FC) ** 8)          # LR4 power transfer, low pass
hp = lambda f: 1.0 / (1.0 + (FC / f) ** 8)          # and high pass
cpx = lambda d: np.array(d['re']) + 1j * np.array(d['im'])
_W = {}


def _weights(who, i, box, hold):
    k = (who, i, box, hold)
    if k not in _W:
        _W[k] = hg.weights(who, i, box, hold)[0]
    return _W[k]


def _levels(p, freqs, plane):
    """per frequency: the level at each angle (dB, each driver levelled to its 0-30 degree window, the two added through the
    crossover) and the head's effect on the window against SICA's box (dB), both averaged in dB over the eight descriptions"""
    a30, w30, _ = _angle_weights()
    win = lambda q: (w30 * q[a30]).sum() / w30.sum()
    out, effs = [], []
    for k, f in enumerate(freqs):
        i = int(np.argmin(np.abs(hg.FQ - f)))
        assert abs(hg.FQ[i] - f) < 1, ('no ring weights at', f)
        lev, eff = [], []
        for b in hg.BOXES:
            box = hg.pts(hg.CASES[b]['p'][i], plane)
            for h in hg.HOLDS:
                wm, wt = _weights('woofer', i, b, h), _weights('tweeter', i, b, h)
                pm, pt = np.abs(wm @ hg.pts(p[k], plane)) ** 2, np.abs(wt @ hg.pts(p[k], plane)) ** 2
                bm, bt = np.abs(wm @ box) ** 2, np.abs(wt @ box) ** 2
                lev.append(10 * np.log10(lp(f) * pm / win(pm) + hp(f) * pt / win(pt)))
                eff.append(10 * np.log10(lp(f) * win(pm) / win(bm) + hp(f) * win(pt) / win(bt)))
        out.append(np.mean(lev, 0)); effs.append(np.mean(eff))
    return np.array(out), np.array(effs)


def _angle_weights():
    """the 0-30 degree window's angles and their weights, and every angle's (sin of the angle, 2.5 degrees at least: the area of
    the ring of directions each stands for)"""
    ang = np.array(ANGLES)
    wall = np.sin(np.radians(np.maximum(ang, 2.5)))
    return ang <= 30, wall[ang <= 30], wall


def score(p, freqs, angles, plane):
    """the smoothness scores (dB, lower is smoother) of the coax with ring pressures p [frequency][ring][point] (head_bem.json's
    p, the six rings, the 57 points), at freqs (Hz, each one of head_bem's), angles (degrees from the axis, head_bem's), in the
    plane 'side', 'up' or 'down': window, spread, off and their sum total; with the directivity (window against the front half)
    and the window lift (the head's effect on the window), dB per frequency"""
    assert tuple(int(a) for a in angles) == ANGLES, angles
    p, f = np.asarray(p), np.asarray(freqs, float)
    L, eff = _levels(p, f, plane)
    a30, w30, wall = _angle_weights()
    x, w = np.log2(f / 1000.0), np.where((f >= DOUBLE[0]) & (f <= DOUBLE[1]), 2.0, 1.0)
    power = lambda sel, ww: 10 * np.log10((10 ** (L[:, sel] / 10) * ww).sum(1) / ww.sum())
    win = power(a30, w30)
    di = win - power(np.ones(len(ANGLES), bool), wall)
    trend_off = lambda y, deg: y - np.polyval(np.polyfit(x, y, deg, w=np.sqrt(w)), x)
    rms = lambda r: float(np.sqrt((w * r ** 2).sum() / w.sum()))
    window = rms(trend_off(eff, 2))
    spread = rms(trend_off(di, 1))
    off = float(np.mean([rms(trend_off(L[:, ANGLES.index(a)] - win, 1)) for a in OFF_AT]))
    return dict(window=window, spread=spread, off=off, total=window + spread + off,
                directivity_db=np.round(di, 2).tolist(), window_lift_db=np.round(eff, 2).tolist())


def box_step_db(case):
    """the woofer on the box against the same piston in an endless wall, dB [frequency][point], from a head_bem.json-style case
    (p's last source is the woofer)"""
    return 20 * np.log10(np.abs(cpx(case['p'])[:, -1, :]) / np.abs(cpx(case['woofer_in_wall'])))


def check(bem_json, bar_json):
    """the built head (bem_json: head_bem.json with cases head_box_mh and head_box) against the bar (bar_json: q_bar.json): each
    direction's total within BAR_TOL of the bar's, and the woofer's box step within STEP_TOL_DB of the study's at STEP_AT, every
    frequency. Writes q_check.json next to bem_json and returns what it writes. Raises ValueError on input that does not fit
    (other angles, directions or frequencies, a case missing): a raise, not an assert, so that python -O keeps the check"""
    B, Q = json.load(open(bem_json)), json.load(open(bar_json))
    if tuple(B['angles_deg']) != ANGLES or tuple(B['dirs']) != tuple(hg.DIRS):
        raise ValueError((B['angles_deg'], B['dirs']))
    for k in ('head_box_mh', 'head_box'):
        if k not in B['result']:
            raise ValueError('head_bem.json has no case %s: run head_bem.py head_box head_box_mh first' % k)
    built, bar = B['result']['head_box_mh'], Q['S180_box']
    if list(built['freq_hz']) != list(bar['freq_hz']):
        raise ValueError((built['freq_hz'], bar['freq_hz']))
    res = dict(note=('The built head on the box (head_bem.json head_box_mh, head_box) against the 2026-12-24 study\'s bar '
                     '(q_bar.json: S180_box, Q_boxW); smoothness.py. Pass: each direction\'s total within %g of the bar, the box step '
                     'within %g dB of the study\'s at %s, every frequency.' % (BAR_TOL, STEP_TOL_DB, STEP_AT)),
               freq_hz=list(built['freq_hz']), bar={}, scores={}, bar_scores={})
    for d in DIRS:
        s, b = score(cpx(built['p']), built['freq_hz'], ANGLES, d), score(cpx(bar['p']), bar['freq_hz'], ANGLES, d)
        res[d], res['bar'][d] = round(s['total'], 4), round(b['total'], 4)
        res['scores'][d], res['bar_scores'][d] = s, b
    step, ref = B['result']['head_box'], Q['Q_boxW']
    if list(step['freq_hz']) != list(ref['freq_hz']):
        raise ValueError((step['freq_hz'], ref['freq_hz']))
    j = [list(B['dirs']).index(d) * len(ANGLES) + ANGLES.index(a) for d, a in STEP_AT]
    got, want = box_step_db(step)[:, j], box_step_db(ref)[:, j]
    res['box_step_freq_hz'] = list(step['freq_hz'])
    res['box_step_db'] = {'%s %d' % da: np.round(got[:, n], 2).tolist() for n, da in enumerate(STEP_AT)}
    res['box_step_bar_db'] = {'%s %d' % da: np.round(want[:, n], 2).tolist() for n, da in enumerate(STEP_AT)}
    res['box_step_dev_db'] = round(float(np.abs(got - want).max()), 3)
    res['dev'] = {d: round(res[d] - res['bar'][d], 4) for d in DIRS}
    res['passed'] = bool(all(abs(res[d] - res['bar'][d]) <= BAR_TOL for d in DIRS) and res['box_step_dev_db'] <= STEP_TOL_DB)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(bem_json)), 'q_check.json'), 'w'), indent=1)
    return res


if __name__ == '__main__':
    if sys.argv[1:] != ['--check']:
        sys.exit('usage: python -I -B analysis/smoothness.py --check')
    r = check(BEM, BAR)
    for d in DIRS:
        print('%-5s built %.2f  bar %.2f  (%+.2f, within %.1f: %s)' % (d, r[d], r['bar'][d], r['dev'][d], BAR_TOL,
                                                                        abs(r['dev'][d]) <= BAR_TOL))
    print('woofer box step: largest departure from the study\'s %.2f dB (within %.1f: %s)' % (
        r['box_step_dev_db'], STEP_TOL_DB, r['box_step_dev_db'] <= STEP_TOL_DB))
    print('PASSED' if r['passed'] else 'FAILED', '- written', os.path.join('head_bem', 'q_check.json'))
    sys.exit(0 if r['passed'] else 1)
