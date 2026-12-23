"""sound_design.py - the numbers and charts behind docs/sound-design.md.

The coax is the owner's SICA 5.5 C 1.5 CP (Z002810, since 2026-12-19); the 6.5 C 1.5 CP (Z004102) is run beside it
for the comparison (coax_compare: the mid's cone travel at the crossover, off axis, directivity).
For each woofer (the plan's SB23NRXS45-4; the owner's alternatives SB23NBACS45-4 and SB23CACS45-4, which share its
motor, frame and voice coil and differ in the cone): two SB20PFCR-00 radiators in 50 L
at the flattest deepest tuning (bass_options.py), the crossover fitted by system.py (220 Hz and 3 kHz), then
- the listening window, on axis and off axis to 60 degrees (the head's BEM gain, TL v2 gain.json, one plane: taken
  for the vertical too, the head being a revolved profile with petals);
- the vertical sum of woofer and coax at the 220 Hz crossover (woofer 287 mm below, 4.7 mm behind, at 3 m);
- the cone travel each woofer and radiator needs for LOUD_DB at 20-150 Hz, against the linear travel: below the
  crossover the motor (identical in all three) sets the distortion for a given travel, so the travel compares them;
- the forward directivity index: on axis against the power average 0-60 degrees (solid-angle weighted). The BEM gives
  no data behind 60 degrees, so this is not the full-sphere DI; it shows whether directivity grows smoothly.

Run: python analysis/sound_design.py  -> analysis/sound_design.json, analysis/charts/11-15_*.png
"""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bass_pr as bp
import bass_options as bo
import system as sy
import xover as xo

CHARTS = os.path.join(HERE, 'charts')
F = sy.F
# validated default palette (dataviz skill, references/palette.md): categorical slots 1-3, text inks, blue ramp
SLOT = ['#257de0', '#f47230', '#00b894']
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUES = ['#84b9f3', '#6aabf1', '#519ced', '#338ced', '#257de0', '#1b64be', '#0f4a96']
SHORT = {'SB23NRXS45-4': 'SB23NRXS45-4 (plan)', 'SB23NBACS45-4': 'SB23NBACS45-4 (aluminium cone)',
         'SB23CACS45-4': 'SB23CACS45-4 (ceramic cone)'}
PICK = 'SB23NBACS45-4'
LOUD_DB = 95.0            # half space, 1 m: a loud level for the excursion comparison
COAX_XMAX_MM = {'Z002810': 4.0, 'Z004102': 4.5}      # SICA's Xmax, defined at 10 % THD (sheet footnote)


def mid_travel(drv, best, coax, level_db):
    """peak cone travel of the coax's mid, mm, when the system plays level_db (its fitted level is at 2.83 V)"""
    h, _ = sy.transfers(best['x'], drv)
    u = sy.mid(coax)['u']                                  # cone velocity at 2.83 V on the mid's terminals, rms
    return np.abs(h[1] * u / sy.S) * 1e3 * math.sqrt(2) * 10 ** ((level_db - best['level']) / 20)


def cal_db(wn):
    """The data sheet's measured sensitivity minus the T/S model's level at 400 Hz (the model reads 1.2-1.3 dB high)."""
    w = bp.WOOFERS[wn]
    return w['sens_2v83_db'] - float(bp.simulate(w, 50.0, None, 0, np.array([400.0]), ql=math.inf)['spl_half_db'][0])


def crossings(a, b, lo, hi):
    m = (F > lo) & (F < hi)
    d = a[m] - b[m]
    return [round(float(F[m][j]), 0) for j in np.where(np.diff(np.sign(d)) != 0)[0]]


def vertical(drv, best, deg):
    """Woofer + coax at vertical angle deg (positive: listener above the coax axis), 3 m."""
    th = math.radians(deg)
    path_w = math.hypot(sy.LISTEN_M * math.cos(th) + sy.WOOFER_BEHIND_M, sy.LISTEN_M * math.sin(th) + sy.SPACING_M)
    on_axis = math.hypot(sy.LISTEN_M, sy.SPACING_M) + sy.WOOFER_BEHIND_M
    shift = np.exp(-1j * sy.W * (path_w - on_axis) / sy.C0)
    ang = str(int(round(abs(deg) / 10.0) * 10))
    r = sy.run(best['x'], drv, None, best['pol'], angles=(ang,))[ang]
    return r['each'][0] * shift + r['each'][1] + r['each'][2]


def forward_di(r):
    angs = [int(a) for a in sy.ANGLES]
    wts = np.array([math.sin(math.radians(max(a, 2.5))) for a in angs])        # solid angle of each 10-degree ring
    pw = np.sqrt(sum(w * np.abs(r[str(a)]['p']) ** 2 for a, w in zip(angs, wts)) / wts.sum())
    return xo.db(r['0']['p']) - xo.db(pw)


def parts(x):
    l1, c1, c2, l2, l3, c3, r3, rm, rt, c4, l4, c5 = x[:12]
    q = lambda v, d=1: round(float(v), d)
    return dict(woofer=[f'series coil {q(l1, 2)} mH (iron core, about {q(sy.K_IRON * l1, 2)} ohm)', f'shunt capacitor {q(c1, 0)} uF'],
                mid=[f'series resistor {q(rm, 2)} ohm', f'series capacitor {q(c2, 0)} uF', f'shunt coil {q(l2, 2)} mH (air core, about {q(sy.K_AIR * l2, 2)} ohm)',
                     f'series coil {q(l3, 2)} mH (air core, about {q(sy.K_AIR * l3, 2)} ohm)', f'shunt capacitor {q(c3, 2)} uF + resistor {q(r3, 2)} ohm'],
                tweeter=[f'series resistor {q(rt, 2)} ohm', f'series capacitor {q(c4, 2)} uF', f'shunt coil {q(l4, 3)} mH (air core)', f'series capacitor {q(c5, 2)} uF'])


def style(ax, title, ylab, xlim, ylim):
    ax.set_xscale('log')
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.grid(True, which='both', color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.set_title(title, color=INK, fontsize=11, loc='left')
    ax.set_ylabel(ylab, color=INK2, fontsize=9)
    ax.set_xlabel('frequency, Hz', color=INK2, fontsize=9)
    pool = (20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000) if xlim[1] / xlim[0] > 300 else \
        (20, 30, 40, 50, 60, 80, 100, 150, 200, 300, 500, 1000, 2000, 5000, 10000, 20000)
    ticks = [t for t in pool if xlim[0] <= t <= xlim[1]]
    ax.set_xticks(ticks)
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: '%gk' % (v / 1000) if v >= 1000 else '%g' % v))


def main():
    out = dict(note='Levels at 2.83 V, 1 m equivalent; the system level is fitted (within 4 dB of the woofer level) (half space below the box front baffle step, full space above). '
                    'Window = power average 0, 10, 20, 30 degrees. All from published data; to be confirmed by measurement.',
               woofers={})
    res = {}
    for wn, w in bp.WOOFERS.items():
        drv = sy.drivers(w)
        best = sy.fit(drv)
        sm = sy.summary(best, drv)
        r = sm['r']
        lv = [xo.db(sy.pw_mean([r[a]['each'][k] for a in sy.WINDOW])) for k in range(3)]
        win = xo.db(sy.pw_mean([r[a]['p'] for a in sy.WINDOW]))
        di = forward_di(r)
        vert = {d: vertical(drv, best, d) for d in (-30, -15, 0, 15, 30)}
        band = (F > 150) & (F < 350)          # the woofer-mid crossover region (above it the coax's own off-axis takes over)
        vdev = {d: round(float(np.abs(xo.db(vert[d][band]) - xo.db(vert[0][band])).max()), 2) for d in (-30, -15, 15, 30)}
        res[wn] = dict(drv=drv, best=best, r=r, lv=lv, win=win, di=di, vert=vert)
        out['woofers'][wn] = dict(
            level_db=round(best['level'], 1), polarity=dict(woofer='+', mid='+' if best['pol'][1] > 0 else 'reversed',
                                                            tweeter='+' if best['pol'][2] > 0 else 'reversed'),
            window_max_dev_db=sm['window_dev_db'], window_rms_db=sm['window_rms_db'], z_min_ohm=sm['z_min_ohm'],
            z_min_at_hz=round(float(F[np.argmin(np.abs(r['0']['zin']))]), 0),
            woofer_mid_cross_hz=crossings(lv[0], lv[1], 60, 1000), mid_tweeter_cross_hz=crossings(lv[1], lv[2], 800, 8000),
            parts=parts(best['x']), part_values=[round(float(v), 3) for v in best['x']],
            forward_di_db={q: round(float(di[np.argmin(abs(F - q))]), 1) for q in (300, 500, 1000, 2000, 3000, 5000, 8000, 12000)},
            off_axis_db={a: {q: round(float(xo.db(r[a]['p'])[np.argmin(abs(F - q))] - xo.db(r['0']['p'])[np.argmin(abs(F - q))]), 1)
                             for q in (500, 1000, 2000, 3000, 5000, 10000)} for a in ('30', '60')},
            vertical_max_change_150_350hz_db=vdev,
            window_db={q: round(float(win[np.argmin(abs(F - q))]), 1) for q in (40, 60, 100, 150, 220, 300, 500, 1000, 2000, 3000, 4000, 6000, 8000, 12000, 16000)})

    # ---- bass: the plan's oval radiators against SB20PFCR-00, every woofer
    prs = {p['model']: p for p in bo.radiators()}
    bass = []
    for wn, w in bp.WOOFERS.items():
        for model in ('SB15SFCR-00', 'SB20PFCR-00'):
            added, e = bo.best_tuning(prs[model], w)
            bass.append(dict(woofer=wn, pr=model, added=added, e=e))
    out['bass'] = [dict(woofer=b['woofer'], radiators='2x ' + b['pr'], added_mass_each_g=float(b['added']),
                        fb_hz=round(b['e']['fb'], 1), f3_hz=round(b['e']['f3'], 1), f6_hz=round(b['e']['f6'], 1),
                        f10_hz=round(b['e']['f10'], 1),
                        max_spl_db={q: round(float(np.interp(q, bo.F, b['e']['max_spl'])) + cal_db(b['woofer']), 1)
                                    for q in (25, 30, 40, 50)}) for b in bass]
    # ---- travel for LOUD_DB (levels calibrated to each data sheet's sensitivity)
    fx = np.logspace(math.log10(20), math.log10(150), 200)
    travel = {}
    for wn, w in bp.WOOFERS.items():
        r = bp.simulate(w, 50.0, sy.pr_choice(w), 2, fx, ql=10.0, volts=2.83)
        k = 10 ** ((LOUD_DB - r['spl_half_db'] - cal_db(wn)) / 20)
        travel[wn] = dict(woofer=100 * r['xd_mm'] * k / w['Xmax_mm'], radiator=100 * r['xp_mm'] * k / prs[sy.PR_MODEL]['travel_mm'], fb=r['fb'])
    out['travel_pct_at_%d_db' % LOUD_DB] = {wn: dict(fb_hz=round(t['fb'], 1),
                                                    woofer_pct_of_xmax={q: round(float(np.interp(q, fx, t['woofer'])), 0) for q in (25, 30, 35, 40, 50, 63, 80, 100)},
                                                    radiator_pct_of_usable={q: round(float(np.interp(q, fx, t['radiator'])), 0) for q in (25, 30, 35, 40, 50)})
                                           for wn, t in travel.items()}
    # ---- the coax: the owner's 5.5 against the 6.5, same woofer (PICK), each with its own fitted crossover
    out['coax'] = '%s (%s)' % (sy.COAXES[sy.COAX]['name'], sy.COAX)
    out['coax_estimates'] = ('bubble %.2f L, woofer %.2f mm behind the coax: the head as built round the 5.5 (cone exit 23 deg, an estimate until measured); the mid\'s spread: '
                             'TL v2 BEM (6.5 cone) moved to the 5.5 cone by two flat pistons (system.cone_spread)'
                             % (sy.BUBBLE_L, 1e3 * sy.WOOFER_BEHIND_M))
    cmp_ = {}
    for coax in ('Z002810', 'Z004102'):
        if coax == sy.COAX:
            drv, best, r, di = res[PICK]['drv'], res[PICK]['best'], res[PICK]['r'], res[PICK]['di']
        else:
            drv = sy.drivers(bp.WOOFERS[PICK], coax); best = sy.fit(drv); r = sy.summary(best, drv)['r']; di = forward_di(r)
        band = (F > 60) & (F < 1000)
        x = mid_travel(drv, best, coax, LOUD_DB)
        i = int(np.argmax(np.where(band, x, 0)))
        third = LOUD_DB + 20 * math.log10(COAX_XMAX_MM[coax] / 3 / x[i])
        lv = [xo.db(sy.pw_mean([r[a]['each'][k] for a in sy.WINDOW])) for k in range(3)]
        cmp_[coax] = dict(name=sy.COAXES[coax]['name'], level_db=round(best['level'], 2),
                          window_max_dev_db=sy.summary(best, drv)['window_dev_db'],
                          mid_tweeter_cross_hz=crossings(lv[1], lv[2], 800, 8000),
                          mid_travel_peak_mm_at_loud=round(float(x[i]), 2), at_hz=round(float(F[i]), 0),
                          level_at_a_third_of_xmax_db=round(third, 1),
                          off_axis_db={a: {q: round(float(xo.db(r[a]['p'])[np.argmin(abs(F - q))] - xo.db(r['0']['p'])[np.argmin(abs(F - q))]), 1)
                                           for q in (1000, 2000, 2500, 3000, 4000, 5000)} for a in ('30', '50', '60')},
                          forward_di_db={q: round(float(di[np.argmin(abs(F - q))]), 1) for q in (1000, 2000, 3000, 4000, 5000, 8000)},
                          x=x, di=di, r=r)
    out['coax_compare'] = {k: {kk: vv for kk, vv in v.items() if kk not in ('x', 'di', 'r')} for k, v in cmp_.items()}
    json.dump(out, open(os.path.join(HERE, 'sound_design.json'), 'w'), indent=1)

    same = 'SB23NBACS45-4 or SB23CACS45-4 (same curve)'
    # chart 11: bass
    fig, ax = plt.subplots(figsize=(9, 4.6))
    picks = [('SB23NRXS45-4', 'SB15SFCR-00', SLOT[1], 'plan: SB23NRXS45-4 + 2 oval SB15SFCR-00'),
             ('SB23NRXS45-4', 'SB20PFCR-00', SLOT[0], 'SB23NRXS45-4 + 2 round SB20PFCR-00'),
             ('SB23NBACS45-4', 'SB20PFCR-00', SLOT[2], same + ' + 2 SB20PFCR-00')]
    for wn, model, col, lab in picks:
        b = [x for x in bass if x['woofer'] == wn and x['pr'] == model][0]
        ax.plot(bo.F, b['e']['rel'], color=col, linewidth=2, label='%s: -3 dB at %.0f Hz' % (lab, b['e']['f3']))
    ax.axhline(-3, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)))
    ax.text(16, -2.6, '-3 dB', color=INK2, fontsize=8)
    style(ax, 'Bass in the 50 L box, relative to 150 Hz (half space, flattest tuning of each pair)', 'dB', (15, 300), (-24, 4))
    ax.legend(frameon=False, fontsize=9, loc='lower right', labelcolor=INK)
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '11_bass.png'), dpi=110); plt.close(fig)

    # chart 12: cone travel for LOUD_DB
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for wn, col, lab in (('SB23NRXS45-4', SLOT[0], 'SB23NRXS45-4 (plan)'), ('SB23NBACS45-4', SLOT[2], same)):
        ax.plot(fx, travel[wn]['woofer'], color=col, linewidth=2, label='%s, box tuned to %.1f Hz' % (lab, travel[wn]['fb']))
    ax.axhline(100, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)))
    ax.text(21, 104, 'end of the linear travel (6.5 mm): distortion rises fast beyond it', color=INK2, fontsize=8)
    style(ax, 'Woofer cone travel needed for %.0f dB at 1 m (half space), %% of its linear travel' % LOUD_DB, '%', (20, 150), (0, 200))
    ax.legend(frameon=False, fontsize=9, loc='upper right', labelcolor=INK)
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '12_travel.png'), dpi=110); plt.close(fig)

    # chart 13: the pick's response, branches and off axis
    R = res[PICK]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
    for k, (lab, col) in enumerate(zip(('woofer', 'mid (coax)', 'tweeter (coax)'), SLOT)):
        a1.plot(F, R['lv'][k], color=col, linewidth=1.6, label=lab)
    a1.plot(F, R['win'], color=INK, linewidth=2.2, label='sum, listening window 0-30 deg')
    style(a1, '%s: what each driver adds, listening window' % PICK, 'dB at 2.83 V, 1 m', (20, 20000), (55, 95))
    a1.legend(frameon=False, fontsize=9, loc='lower center', labelcolor=INK)
    ref = xo.db(R['r']['0']['p'])
    for i, a in enumerate(sy.ANGLES):
        y = xo.db(R['r'][a]['p']) - ref
        a2.plot(F, y, color=BLUES[i], linewidth=1.6, label='%s deg' % a)
    style(a2, 'Off axis, relative to on axis (sideways; taken alike upwards)', 'dB', (100, 20000), (-24, 6))
    a2.legend(frameon=False, fontsize=8, loc='lower left', ncol=2, labelcolor=INK)
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '13_response.png'), dpi=110); plt.close(fig)

    # chart 14: vertical at the woofer-mid crossover, and forward DI
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.6))
    cols = {-30: SLOT[0], -15: '#84b9f3', 15: '#f9b48f', 30: SLOT[1]}
    for d in (-30, -15, 15, 30):
        a1.plot(F, xo.db(R['vert'][d]) - xo.db(R['vert'][0]), color=cols[d], linewidth=1.8,
                label='%+d deg (%s the coax axis)' % (d, 'above' if d > 0 else 'below'))
    a1.axhline(0, color=INK2, linewidth=0.8)
    style(a1, '%s: woofer + coax, up and down, against straight ahead' % PICK, 'dB', (60, 2000), (-6, 3))
    a1.legend(frameon=False, fontsize=9, loc='lower left', labelcolor=INK)
    for coax, col in (('Z002810', SLOT[0]), ('Z004102', SLOT[1])):
        a2.plot(F, cmp_[coax]['di'], color=col, linewidth=2, label=cmp_[coax]['name'] + (' (chosen)' if coax == sy.COAX else ''))
    style(a2, 'Forward directivity index: on axis against the 0-60 deg average', 'dB', (100, 20000), (-1, 8))
    a2.legend(frameon=False, fontsize=9, loc='upper left', labelcolor=INK)
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '14_directivity.png'), dpi=110); plt.close(fig)

    # chart 15: impedance
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for (wn, col) in zip(bp.WOOFERS, SLOT):
        ax.plot(F, np.abs(res[wn]['r']['0']['zin']), color=col, linewidth=2, label=SHORT[wn])
    style(ax, 'Load on the amplifier', 'ohm', (20, 20000), (0, 40))
    ax.axhline(3.2, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)))
    ax.text(1100, 3.7, '3.2 ohm (80 % of 4 ohm)', color=INK2, fontsize=8)
    ax.legend(frameon=False, fontsize=9, loc='upper left', labelcolor=INK)
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '15_impedance.png'), dpi=110); plt.close(fig)

    # chart 16: the coax: mid travel at the crossover, and 50 degrees off axis, 5.5 against 6.5
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.6))
    for coax, col in (('Z002810', SLOT[0]), ('Z004102', SLOT[1])):
        c = cmp_[coax]
        a1.plot(F, 100 * c['x'] / COAX_XMAX_MM[coax], color=col, linewidth=2,
                label='%s: Xmax %.1f mm' % (c['name'], COAX_XMAX_MM[coax]))
        a2.plot(F, xo.db(c['r']['50']['p']) - xo.db(c['r']['0']['p']), color=col, linewidth=2, label=c['name'])
    a1.axhline(100 / 3, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)))
    a1.text(62, 36, 'a third of Xmax (SICA states Xmax at 10 % distortion)', color=INK2, fontsize=8)
    style(a1, 'Coax mid: cone travel for %.0f dB at 1 m, %% of Xmax' % LOUD_DB, '%', (60, 1000), (0, 60))
    a1.legend(frameon=False, fontsize=9, loc='upper right', labelcolor=INK)
    a2.axhline(0, color=INK2, linewidth=0.8)
    style(a2, 'Whole speaker 50 deg off axis, relative to on axis', 'dB', (500, 10000), (-18, 4))
    a2.legend(frameon=False, fontsize=9, loc='lower left', labelcolor=INK)
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '16_coax_compare.png'), dpi=110); plt.close(fig)
    return out


if __name__ == '__main__':
    o = main()
    for wn, v in o['woofers'].items():
        print(wn, {k: v[k] for k in ('level_db', 'polarity', 'window_max_dev_db', 'window_rms_db', 'z_min_ohm', 'z_min_at_hz',
                                     'woofer_mid_cross_hz', 'mid_tweeter_cross_hz', 'vertical_max_change_150_350hz_db')})
        print('   DI', v['forward_di_db'], ' off axis', v['off_axis_db'])
    for b in o['bass']:
        print(b)
    print(json.dumps(o['travel_pct_at_%d_db' % LOUD_DB]))
    print(o['coax'], '|', o['coax_estimates'])
    for k, v in o['coax_compare'].items():
        print(k, json.dumps(v))
