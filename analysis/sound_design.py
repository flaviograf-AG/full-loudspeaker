"""sound_design.py - the numbers and charts behind docs/sound-design.md.

The coax is the owner's SICA 5.5 C 1.5 CP (Z002810, since 2026-12-19); the 6.5 C 1.5 CP (Z004102) is run beside it
for the comparison (coax_compare: the mid's cone travel at the crossover, off axis, directivity).
The woofer is the owner's SB23CACS45-4 (system.PICK; from SB's measured files since 2026-12-23) with two SB20PFCR-00
radiators in 50 L at the flattest deepest tuning (bass_options.py); the crossover fitted by system.py (220 Hz and
3 kHz, the woofer's compensation network included). The bass study (chart 11, 'bass') keeps the plan's SB23NRXS45-4
and the aluminium SB23NBACS45-4 beside it. Then
- the listening window, on axis and off axis to 60 degrees (the head's BEM gain, head_gain.json, one plane: taken
  for the vertical too, the head being a revolved profile with petals);
- the vertical sum of woofer and coax at the 220 Hz crossover (woofer 287 mm below, 2.8 mm behind, at 3 m);
- the cone travel the woofer and radiators need for LOUD_DB at 20-150 Hz, against their linear travel;
- the most each part allows (chart 17): cone travel against Xmax and voltage against the rated power, for woofer,
  radiators and the coax's mid, through the crossover;
- the crossover itself (chart 18): circuit, each branch's filter and its acoustic phase;
- the forward directivity index: on axis against the power average 0-60 degrees (solid-angle weighted). The BEM gives
  no data behind 60 degrees, so this is not the full-sphere DI; it shows whether directivity grows smoothly.

Run: python analysis/sound_design.py  -> analysis/sound_design.json, analysis/charts/11-18_*.png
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
PICK = sy.PICK
LOUD_DB = 95.0            # half space, 1 m: a loud level for the excursion comparison
COAX_XMAX_MM = {'Z002810': 4.0, 'Z004102': 4.5}      # SICA's Xmax, defined at 10 % THD (sheet footnote)
# rated power (data sheets), taken as an rms voltage on the driver: SB "rated power handling" 60 W (IEC 268-5, power on
# the rated impedance, 4 ohm: 15.5 V, as bass_options.V_RATED); SICA's woofer section 120 W (AES: 2 h pink noise, 6 dB
# crest factor, power on the rated Zmin, here the measured impedance's lowest above resonance, 6.45 ohm). SICA states
# none for the tweeter, so the tweeter is not limited here.
RATED_W = {'woofer': 60.0, 'mid': 120.0}
RESISTOR_W = (10, 25, 50, 100, 200)      # usual power ratings of wirewound resistors in aluminium cases


def mid_travel(drv, best, coax, level_db):
    """peak cone travel of the coax's mid, mm, when the system plays level_db (its fitted level is at 2.83 V)"""
    h, _ = sy.transfers(best['x'], drv)
    u = sy.mid(coax)['u']                                  # cone velocity at 2.83 V on the mid's terminals, rms
    return np.abs(h[1] * u / sy.S) * 1e3 * math.sqrt(2) * 10 ** ((level_db - best['level']) / 20)


def cal_db(wn):
    """What to add to bass_pr's T/S model (voice coil Re + s Le) for the real level per volt, half space: for power
    limits only (travel per dB does not depend on it, see bass_max). The owner's woofer: its level from SB's measured
    files (system.woofer), 20-100 Hz. The others: the sheet's sensitivity minus the model at 400 Hz, which puts their
    bass about 1.3 dB too low (Le understates the coil's losses at 400 Hz: test_system)."""
    w = bp.WOOFERS[wn]
    if wn == PICK:
        m = (F > 20) & (F < 100)
        le = bp.simulate(w, 50.0, sy.pr_choice(w), 2, F[m], ql=10.0, volts=2.83)['spl_half_db']
        return float(np.mean(xo.db(sy.woofer(w)['half'][m]) - le))
    return w['sens_2v83_db'] - float(bp.simulate(w, 50.0, None, 0, np.array([400.0]), ql=math.inf)['spl_half_db'][0])


def bass_max(b, pr):
    """the loudest sine (half space, 1 m) of a woofer and radiator pair (b from bass_options.best_tuning), and the
    limit at each of bo.F. Below the crossover the cone's travel per dB is fixed by its area, the box and the radiators
    (bass_pr: the volume velocity per mm of travel), so a level correction moves only the power limit (2026-12-23 review:
    it had been added to all, which made two woofers of the same cone area differ in travel)."""
    r, w = b['e']['r'], bp.WOOFERS[b['woofer']]
    spl = r['spl_half_db']
    caps = {'woofer travel': spl + 20 * np.log10(w['Xmax_mm'] / r['xd_mm']),
            'radiator travel': spl + 20 * np.log10(pr['travel_mm'] / r['xp_mm']),
            'woofer power': spl + 20 * np.log10(bo.V_RATED / 2.83) + cal_db(b['woofer'])}
    a = np.array(list(caps.values()))
    return a.min(axis=0), np.array(list(caps))[a.argmin(axis=0)]


def zmin_above(path, f_lo):
    """the lowest measured impedance above f_lo (above the resonance): the 'rated Zmin' the power ratings use"""
    f, z, _ = xo.read_curve(path)
    return float(z[f > f_lo].min())


def limits(drv, best, res_w, net=None):
    """For each limit, the amplifier voltage (rms, sine) at which it is reached, on F: woofer and radiator travel,
    woofer and mid power, mid travel. res_w: the woofer's bp.simulate result (measured voice coil). net: the networks
    (system.networks_a by default; parts_round passes the stocked parts'). The woofer's level
    is SB's measurement, the model's raised by drv['w']['model_shift_db']: its travel per volt is raised alike, so the
    travel limits stay where the model puts them in dB (bass_max). The mid's travel is SICA's T/S model, its level
    SICA's measurement: they differ by -2.3 to +2.4 dB from 150 Hz to 1 kHz, so its travel limit is uncertain by
    about 2 dB."""
    h, _ = sy.transfers(best['x'], drv, net=net)
    hw, hm = np.abs(h[0]), np.abs(h[1])
    up = 10 ** (drv['w']['model_shift_db'] / 20)
    pr = [p for p in bo.radiators() if p['model'] == sy.PR_MODEL][0]
    x_m = np.abs(h[1] * sy.mid()['u'] / sy.S) * 1e3 * math.sqrt(2) / 2.83          # mid cone, mm peak per amplifier volt
    zm = zmin_above(xo.sica_file(sy.COAX, 'woofer', 'zma'), 150.0)
    return {'woofer travel (Xmax %.1f mm)' % bp.WOOFERS[PICK]['Xmax_mm']: bp.WOOFERS[PICK]['Xmax_mm'] / (res_w['xd_mm'] * up / 2.83 * hw),
            'radiator travel (%.1f mm usable)' % pr['travel_mm']: pr['travel_mm'] / (res_w['xp_mm'] * up / 2.83 * hw),
            'woofer power (%.0f W on 4 ohm)' % RATED_W['woofer']: bo.V_RATED / hw,
            'mid travel (Xmax %.1f mm, 10 %% THD)' % COAX_XMAX_MM[sy.COAX]: COAX_XMAX_MM[sy.COAX] / x_m,
            'mid power (%.0f W on %.2f ohm)' % (RATED_W['mid'], zm): math.sqrt(RATED_W['mid'] * zm) / hm}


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


def comp_power(drv, best, volts):
    """heat in the compensation network's resistor (W) at an amplifier voltage (rms sine), on F"""
    h, _ = sy.transfers(best['x'], drv)
    rz, lz, cz = best['x'][12:15]
    z = rz + sy.S * lz * 1e-3 + sy.K_IRON * lz + 1 / (sy.S * cz * 1e-6)
    return np.abs(h[0] * volts / z) ** 2 * rz


def parts(x, rz_w=None):
    l1, c1, c2, l2, l3, c3, r3, rm, rt, c4, l4, c5, rz, lz, cz = x
    q = lambda v, d=1: round(float(v), d)
    heat = f', at least {rz_w:.0f} W' if rz_w else ''
    return dict(woofer=[f'series coil {q(l1, 2)} mH (iron core, about {q(sy.K_IRON * l1, 2)} ohm)', f'shunt capacitor {q(c1, 0)} uF',
                        f'across the woofer, in series: resistor {q(rz, 2)} ohm{heat}, coil {q(lz, 1)} mH (iron core, about '
                        f'{q(sy.K_IRON * lz, 2)} ohm), capacitor {q(cz, 0)} uF (non-polar electrolytics in parallel)'],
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
    out = dict(note='Levels at 2.83 V, 1 m equivalent, free field: full space in the deep bass, half space above the box front\'s '
                    'baffle step (system.baffle_step; the bass table alone is half space, the woofer on an infinite wall). '
                    'The system level is fitted, up to 4 dB under the woofer level, never above. Window = power average 0, 10, 20, 30 degrees. '
                    'From the makers\' measured files (SB23CACS45-4, SICA Z002810) and data sheets; to be confirmed by measurement.',
               woofers={})
    res = {}
    for wn in (PICK,):
        w = bp.WOOFERS[wn]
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
        rz_worst = float(comp_power(drv, best, bo.V_RATED).max())
        rz_w = next(v for v in RESISTOR_W if v >= rz_worst)
        out['woofers'][wn] = dict(
            level_db=round(best['level'], 1), polarity=dict(woofer='+', mid='+' if best['pol'][1] > 0 else 'reversed',
                                                            tweeter='+' if best['pol'][2] > 0 else 'reversed'),
            window_max_dev_db=sm['window_dev_db'], window_rms_db=sm['window_rms_db'], z_min_ohm=sm['z_min_ohm'],
            z_min_at_hz=round(float(F[np.argmin(np.abs(r['0']['zin']))]), 0),
            woofer_mid_cross_hz=crossings(lv[0], lv[1], 60, 1000), mid_tweeter_cross_hz=crossings(lv[1], lv[2], 800, 8000),
            parts=parts(best['x'], rz_w=rz_w), part_values=[round(float(v), 3) for v in best['x']], part_names=sy.NAMES,
            forward_di_db={q: round(float(di[np.argmin(abs(F - q))]), 1) for q in (300, 500, 1000, 2000, 3000, 5000, 8000, 12000)},
            off_axis_db={a: {q: round(float(xo.db(r[a]['p'])[np.argmin(abs(F - q))] - xo.db(r['0']['p'])[np.argmin(abs(F - q))]), 1)
                             for q in (500, 1000, 2000, 3000, 5000, 10000)} for a in ('30', '60')},
            vertical_max_change_150_350hz_db=vdev,
            window_db={q: round(float(win[np.argmin(abs(F - q))]), 1) for q in (40, 60, 100, 150, 220, 300, 500, 1000, 2000, 3000, 4000, 6000, 8000, 12000, 16000)})

    # ---- bass: the plan's oval radiators against SB20PFCR-00, every woofer
    prs = {p['model']: p for p in bo.radiators()}
    bass = []
    for wn, w in bp.WOOFERS.items():
        for model in ('SB15SFCR-00', 'SB20PFCR-00', 'RSS210-PR'):
            added, e = bo.best_tuning(prs[model], w)
            bass.append(dict(woofer=wn, pr=model, added=added, e=e))
    for b in bass:
        b['max'], b['limit'] = bass_max(b, prs[b['pr']])
    out['bass'] = [dict(woofer=b['woofer'], radiators='2x ' + b['pr'], added_mass_each_g=float(b['added']),
                        fb_hz=round(b['e']['fb'], 1), f3_hz=round(b['e']['f3'], 1), f6_hz=round(b['e']['f6'], 1),
                        f10_hz=round(b['e']['f10'], 1),
                        max_spl_db={q: round(float(np.interp(q, bo.F, b['max'])), 1) for q in (25, 30, 40, 50)},
                        first_limit={q: str(b['limit'][int(np.argmin(abs(bo.F - q)))]) for q in (25, 30, 40, 50)}) for b in bass]
    # ---- travel for LOUD_DB: the model's own travel per dB, which the level correction does not move (bass_max)
    fx = np.logspace(math.log10(20), math.log10(150), 200)
    travel = {}
    for wn in bp.WOOFERS:
        w = bp.WOOFERS[wn]
        r = bp.simulate(w, 50.0, sy.pr_choice(w), 2, fx, ql=10.0, volts=2.83)
        k = 10 ** ((LOUD_DB - r['spl_half_db']) / 20)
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
    # ---- the most each part allows, and the compensation resistor's heat
    R = res[PICK]
    lim = limits(R['drv'], R['best'], R['drv']['w']['sim'])
    v_env = np.min(np.array(list(lim.values())), axis=0)
    first = np.argmin(np.array(list(lim.values())), axis=0)
    names = list(lim)
    win = R['win']
    out['max_level'] = dict(
        note='sine, the first limit reached at each frequency; 1 m equivalent, listening window. The tweeter has no rated power on '
             'SICA\'s sheet and is not limited here, so above the mid/tweeter crossover this is the mid\'s limit only; the amplifier '
             'is not limited either (20 V = 100 W into 4 ohm).',
        at_hz={q: dict(max_db=round(float(win[i] + 20 * math.log10(v_env[i] / 2.83)), 1), amp_volts=round(float(v_env[i]), 1),
                       limit=names[first[i]]) for q in (25, 30, 40, 50, 63, 80, 100, 150, 220, 300, 500, 1000, 3000)
               for i in [int(np.argmin(abs(F - q)))]})
    each = R['r']['0']['each']
    gap = lambda a, b, q: abs(((np.degrees(np.angle(each[a][q] / each[b][q])) + 180) % 360) - 180)
    i220, i3k = int(np.argmin(abs(F - 220))), int(np.argmin(abs(F - 3000)))
    out['crossover_phase_gap_deg'] = {'woofer_mid_220hz': round(float(gap(0, 1, i220)), 0), 'mid_tweeter_3khz': round(float(gap(1, 2, i3k)), 0),
                                      'note': 'on axis, polarity included: 0 = in step'}
    rz60 = comp_power(R['drv'], R['best'], bo.V_RATED)
    rz_env = comp_power(R['drv'], R['best'], v_env)
    out['compensation_resistor'] = dict(watts_at_2v83=round(float(comp_power(R['drv'], R['best'], 2.83).max()), 2),
                                        watts_at_woofer_rating=round(float(rz60.max()), 0), at_hz=round(float(F[np.argmax(rz60)]), 0),
                                        amp_volts_there_at_first_limit=round(float(v_env[np.argmax(rz60)]), 1),
                                        watts_within_limits=round(float(rz_env.max()), 0), within_at_hz=round(float(F[np.argmax(rz_env)]), 0),
                                        rating_w=next(v for v in RESISTOR_W if v >= rz60.max()),
                                        note='sine at 2.83 V; at the woofer\'s rated 60 W on 4 ohm (15.5 V: past the woofer\'s travel '
                                             'there, so it cannot be played clean); and at the loudest sine before any part\'s limit. '
                                             'Music heats it far less; it goes on a heat sink sized from its datasheet, clear of the printed board')
    json.dump(out, open(os.path.join(HERE, 'sound_design.json'), 'w'), indent=1)

    same = 'SB23NBACS45-4 or SB23CACS45-4 (same shape)'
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
    t = travel[PICK]
    ax.plot(fx, t['woofer'], color=SLOT[0], linewidth=2, label='woofer %s (the SB23NBACS45-4 the same), %% of Xmax 6.5 mm' % PICK)
    ax.plot(fx, t['radiator'], color=SLOT[1], linewidth=2, label='each radiator (2x %s), %% of its usable travel' % sy.PR_MODEL)
    ax.axhline(100, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)))
    ax.text(50, 104, 'end of the linear travel: distortion rises fast beyond it', color=INK2, fontsize=8)
    style(ax, 'Cone travel needed for %.0f dB at 1 m (half space), box tuned to %.1f Hz' % (LOUD_DB, t['fb']), '%', (20, 150), (0, 200))
    ax.legend(frameon=False, fontsize=9, loc='upper right', labelcolor=INK)
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '12_travel.png'), dpi=110); plt.close(fig)

    # chart 13: the pick's response, branches and off axis
    R = res[PICK]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
    for k, (lab, col) in enumerate(zip(('woofer', 'mid (coax)', 'tweeter (coax)'), SLOT)):
        a1.plot(F, R['lv'][k], color=col, linewidth=1.6, label=lab)
    a1.plot(F, R['win'], color=INK, linewidth=2.2, label='sum, listening window 0-30 deg')
    a1.plot(F, xo.db(R['drv']['w']['p']), color=SLOT[0], linewidth=1.2, linestyle=(0, (4, 3)), label='each driver alone, no crossover')
    for k, key in ((1, 'm'), (2, 't')):
        a1.plot(F, xo.db(sy.pw_mean([R['drv'][key]['p'][a] for a in sy.WINDOW])), color=SLOT[k], linewidth=1.2, linestyle=(0, (4, 3)))
    style(a1, '%s: what each driver adds, listening window' % PICK, 'dB at 2.83 V, 1 m', (20, 20000), (55, 105))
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
    fig, (ax, a2) = plt.subplots(1, 2, figsize=(13, 4.4))
    zin = R['r']['0']['zin']
    x_open = R['best']['x'].copy(); x_open[sy.NAMES.index('Cz uF')] = 1e-6
    z_open = sy.transfers(x_open, R['drv'])[1]
    ax.plot(F, np.abs(zin), color=SLOT[0], linewidth=2, label='the speaker')
    ax.plot(F, np.abs(z_open), color=SLOT[1], linewidth=1.4, linestyle=(0, (4, 3)), label='the same parts, compensation network removed')
    style(ax, 'Load on the amplifier', 'ohm', (20, 20000), (0, 30))
    ax.axhline(3.2, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)))
    ax.text(1100, 3.7, '3.2 ohm (80 % of 4 ohm)', color=INK2, fontsize=8)
    ax.legend(frameon=False, fontsize=9, loc='upper left', labelcolor=INK)
    a2.plot(F, np.degrees(np.angle(zin)), color=SLOT[0], linewidth=2)
    a2.axhline(0, color=INK2, linewidth=0.8)
    style(a2, 'Its phase (how reactive the load is)', 'degrees', (20, 20000), (-60, 60))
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

    # chart 17: the most each part allows
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
    looks = [(SLOT[0], '-'), (SLOT[2], '-'), ('#0f4a96', (0, (4, 2))), (SLOT[1], '-'), ('#c2410c', (0, (4, 2)))]
    for (lab, v), (col, ls) in zip(lim.items(), looks):
        a1.plot(F, win + 20 * np.log10(v / 2.83), color=col, linewidth=1.5, linestyle=ls, label=lab)
    a1.plot(F, win + 20 * np.log10(v_env / 2.83), color=INK, linewidth=2.4, label='the speaker: the first limit reached')
    style(a1, 'Loudest sine before a part reaches its limit, 1 m, free field', 'dB', (20, 5000), (85, 125))
    a1.axvspan(2900, 5000, color='#f2f2f2', zorder=0)
    a1.text(2950, 122, 'tweeter not\nchecked (no\nrating from\nSICA)', color=INK2, fontsize=7, va='top')
    a1.legend(frameon=False, fontsize=8, loc='lower right', labelcolor=INK)
    a2.plot(F, v_env, color=INK, linewidth=2.2)
    for vv, lab in ((20.0, '100 W into 4 ohm'), (28.3, '200 W into 4 ohm')):
        a2.axhline(vv, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)))
        a2.text(1200, vv + 1, lab, color=INK2, fontsize=8)
    a2.text(240, 6, 'above about 165 Hz a 200 W amplifier clips before\nthe woofer and mid reach their limits', color=INK2, fontsize=8)
    style(a2, 'Amplifier voltage (rms sine) at that point', 'V', (20, 5000), (0, 60))
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '17_max_level.png'), dpi=110); plt.close(fig)

    # chart 18: the crossover: circuit, filters, acoustic phase
    fig = plt.figure(figsize=(13, 9.4))
    gs = fig.add_gridspec(2, 2, height_ratios=(1.15, 1))
    schematic(fig.add_subplot(gs[0, :]), R['best'])
    h, _ = sy.transfers(R['best']['x'], R['drv'])
    a1, a2 = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
    each, tot = R['r']['0']['each'], xo.db(R['r']['0']['p'])
    for k, (lab, col) in enumerate(zip(('woofer', 'mid', 'tweeter'), SLOT)):
        a1.plot(F, 20 * np.log10(np.abs(h[k])), color=col, linewidth=1.8, label=lab)
        raw = np.degrees(np.angle(each[k]))
        ph = np.where(np.r_[False, np.abs(np.diff(raw)) > 180], np.nan, raw)       # no line across a wrap
        ph[xo.db(each[k]) < tot - 20] = np.nan                          # where the branch plays (within 20 dB of the sum)
        ok = ~np.isnan(ph)
        edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        for s, e in zip(edges[::2], edges[1::2]):
            if e - s < 4:
                ph[s:e] = np.nan                                        # no stray pieces of a few points
        a2.plot(F, ph, color=col, linewidth=1.6, label=lab)
    style(a1, 'Each filter: voltage on the driver over the amplifier\'s', 'dB', (20, 20000), (-40, 5))
    a1.legend(frameon=False, fontsize=9, loc='lower left', labelcolor=INK)
    for fc in (220, 3000):
        a2.axvline(fc, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)))
    style(a2, 'Acoustic phase on axis: %.0f deg apart at 220 Hz, %.0f at 3 kHz'
          % (out['crossover_phase_gap_deg']['woofer_mid_220hz'], out['crossover_phase_gap_deg']['mid_tweeter_3khz']),
          'degrees', (60, 15000), (-180, 180))
    a2.set_yticks((-180, -90, 0, 90, 180))
    a2.legend(frameon=False, fontsize=9, loc='lower left', labelcolor=INK)
    fig.tight_layout(); fig.savefig(os.path.join(CHARTS, '18_crossover.png'), dpi=110); plt.close(fig)
    return out


def schematic(ax, best):
    """the crossover as a drawing (matplotlib: schemdraw, the usual library, is not installed): one ladder per driver,
    series parts on the top wire, parts to the return wire standing, the driver at the right with its polarity"""
    x = dict(zip(sy.NAMES, best['x']))
    v = lambda n, d=2: ('%.' + str(d) + 'f') % x[n]
    rows = [('woofer  %s' % PICK, [('s', 'L1  %s mH\niron core' % v('L1 mH')), ('p', 'C1\n%s uF' % v('C1 uF', 0)),
                                    ('p', 'Rz %s ohm\nLz %s mH\nCz %s uF' % (v('Rz ohm'), v('Lz mH', 1), v('Cz uF', 0)))], best['pol'][0]),
            ('mid  (coax)', [('s', 'Rm\n%s ohm' % v('Rm ohm')), ('s', 'C2\n%s uF' % v('C2 uF', 0)), ('p', 'L2\n%s mH' % v('L2 mH')),
                             ('s', 'L3\n%s mH' % v('L3 mH')), ('p', 'C3 %s uF\nR3 %s ohm' % (v('C3 uF'), v('R3 ohm')))], best['pol'][1]),
            ('tweeter  (coax)', [('s', 'Rt\n%s ohm' % v('Rt ohm')), ('s', 'C4\n%s uF' % v('C4 uF')), ('p', 'L4\n%s mH' % v('L4 mH', 3)),
                                 ('s', 'C5\n%s uF' % v('C5 uF'))], best['pol'][2])]
    ax.set_xlim(-1.2, 15.5); ax.set_ylim(-0.4, 3 * 3.0 + 0.3); ax.axis('off')
    for r, (name, items, pol) in enumerate(rows):
        top, bot = 3.0 * (2 - r) + 2.0, 3.0 * (2 - r) + 0.6
        xx = 0.0
        ax.plot([xx], [top], 'o', color=INK, markersize=5); ax.plot([xx], [bot], 'o', color=INK, markersize=5)
        ax.text(-0.25, top, '+', color=INK, fontsize=10, ha='right', va='center')
        ax.text(-0.25, bot, '-', color=INK, fontsize=10, ha='right', va='center')
        for kind, lab in items:
            if kind == 's':
                ax.plot([xx, xx + 0.4], [top, top], color=INK, linewidth=1.2)
                ax.add_patch(matplotlib.patches.Rectangle((xx + 0.4, top - 0.22), 1.6, 0.44, fill=False, edgecolor=SLOT[0], linewidth=1.5))
                ax.text(xx + 1.2, top + 0.32, lab, color=INK, fontsize=8, ha='center', va='bottom')
                ax.plot([xx + 2.0, xx + 2.4], [top, top], color=INK, linewidth=1.2)
                xx += 2.4
            else:
                step = 1.0 + (1.1 if '\n' in lab and len(lab) > 14 else 0.6)
                ax.plot([xx, xx + step], [top, top], color=INK, linewidth=1.2)
                xc = xx + 0.5
                ax.plot([xc, xc], [top, top - 0.25], color=INK, linewidth=1.2)
                ax.add_patch(matplotlib.patches.Rectangle((xc - 0.2, bot + 0.25), 0.4, top - bot - 0.5, fill=False, edgecolor=SLOT[1], linewidth=1.5))
                ax.plot([xc, xc], [bot, bot + 0.25], color=INK, linewidth=1.2)
                ax.text(xc + 0.3, (top + bot) / 2, lab, color=INK, fontsize=8, ha='left', va='center')
                xx += step
        xe = 12.2
        ax.plot([xx, xe], [top, top], color=INK, linewidth=1.2)
        ax.plot([0, xe], [bot, bot], color=INK, linewidth=1.2)
        ax.add_patch(matplotlib.patches.Rectangle((xe, bot + 0.1), 0.9, top - bot - 0.2, fill=True, facecolor='#f2f2f2', edgecolor=INK, linewidth=1.2))
        ax.text(xe + 0.45, top - 0.35, '+' if pol > 0 else '-', color=INK, fontsize=11, ha='center', va='center')
        ax.text(xe + 0.45, bot + 0.35, '-' if pol > 0 else '+', color=INK, fontsize=11, ha='center', va='center')
        ax.text(xe + 1.1, (top + bot) / 2, name + ('' if pol > 0 else '\nwired reversed'), color=INK, fontsize=9, ha='left', va='center')
    ax.set_title('The crossover (values as fitted: round to stocked parts and re-check before buying)', color=INK, fontsize=11, loc='left')


if __name__ == '__main__':
    o = main()
    for wn, v in o['woofers'].items():
        print(wn, {k: v[k] for k in ('level_db', 'polarity', 'window_max_dev_db', 'window_rms_db', 'z_min_ohm', 'z_min_at_hz',
                                     'woofer_mid_cross_hz', 'mid_tweeter_cross_hz', 'vertical_max_change_150_350hz_db')})
        print('   DI', v['forward_di_db'], ' off axis', v['off_axis_db'])
        print('   parts', json.dumps(v['parts']))
    print('max level', json.dumps(o['max_level']['at_hz']))
    print('compensation resistor', json.dumps(o['compensation_resistor']))
    for b in o['bass']:
        print(b)
    print(json.dumps(o['travel_pct_at_%d_db' % LOUD_DB]))
    print(o['coax'], '|', o['coax_estimates'])
    for k, v in o['coax_compare'].items():
        print(k, json.dumps(v))
