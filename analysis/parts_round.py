"""parts_round.py - the fitted crossover rounded to parts that are stocked, and the response checked again with them.

Method (as VituixCAD's optimiser and XSim are used by hand): round one part at a time to the stocked values next to it,
refit all the parts not yet rounded after each, keep the candidate that leaves the lowest cost (of those within 0.3 %
of it, the cheapest, then the smallest); coils first (their resistance comes with the part), then the capacitors, the
resistors last (they take up what is left). Real coil resistances and electrolytic capacitors' ESR replace the per-mH
estimates of system.py once a part is chosen. One stocked part per position, never two in parallel or in series
(owner's option A, 2026-12-24: fewer parts in the signal; the scratch study of that day found the same response).
Then a tolerance spread: each part drawn within its tolerance (Monte Carlo), the listening window's spread reported.

Part data (values stocked, resistance, ESR, sizes, tolerances, prices) with their sources: analysis/parts_catalogue.json
(quint-store, the owner's preferred shop, 2026-12-24; the 50 W resistor from elsewhere).
Then the parts' duty: a sine at every frequency held to the drivers' limits and the ceiling for test tones (60 W into
4 ohm), and the speaker's power rating, pink noise as SICA rates the coax, from how the crossover shares it out, the
first of the parts' heat limits and the radiators' mechanical limit (power_rating, 2026-12-26).
Writes analysis/parts_bom.json (read by box/box_layout.py and box/build_board.py) and chart 19.

Prior art checked: VituixCAD (optimiser with E-series rounding; the method copied, the program cannot be scripted);
XSim (manual rounding); the "round the coils first, resistors last" order is the usual hand method (e.g. Troels
Gravesen's and Jeff Bagby's write-ups); scipy's least_squares is system.fit's own. The power rating: SICA's "Rated
Power AES" (Z002810.pdf: pink noise, 6 dB crest factor; AES2 the pink-noise method it names) and IEC 60268-5's rated
noise power convention (watts on the rated impedance); no library computes a passive network's noise duty, so the
model's own walk is used.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bass_options as bo                                             # noqa: E402
import system as sy                                                   # noqa: E402
import sound_design as sd                                             # noqa: E402
import xover as xo                                                    # noqa: E402
from xover import series, shunt, L, C, R, ser                         # noqa: E402

CAT = json.load(open(os.path.join(HERE, 'parts_catalogue.json'), encoding='utf-8'))

# the 14 parts of system.networks_a, in its order, with the family each is bought from. Rm and Rt: 20 W (the audit
# of 2026-12-24 found up to 16 W in them from a 100 W sine), Rz: 50 W on its plate (see test_hot_resistor)
PARTS = [('L1', 'iron_coil'), ('C1', 'bipolar'), ('C2', 'bipolar'), ('L2', 'air_coil'), ('L3', 'air_coil'), ('C3', 'film'),
         ('Rm', 'resistor_20w'), ('Rt', 'resistor_20w'), ('C4', 'film'), ('L4', 'air_coil'), ('C5', 'film'),
         ('Rz', 'resistor_50w'), ('Lz', 'iron_coil'), ('Cz', 'bipolar')]
ORDER = ['Lz', 'L1', 'L2', 'L3', 'L4', 'Cz', 'C1', 'C2', 'C5', 'C3', 'C4', 'Rz', 'Rm', 'Rt']
IDX = {n: i for i, (n, _) in enumerate(PARTS)}
TIE = 0.02                    # candidates within 2 % of the best fit's cost count as the same sound: the window's rms
                              # moves by about 0.03 dB (scratch study 2026-12-24: 0.3 % EUR 225, 2 % EUR 181 a speaker)


def Cdf(c, df):
    """a capacitor with loss factor df: Z = (df - j) / (w C), i.e. ESR = df / (w C) at every frequency"""
    return lambda f: (df - 1j) / (2 * np.pi * np.asarray(f) * c)


def net_with(chosen):
    """system.networks_a with real parts: each chosen coil's own resistance (the others: system.py's per-mH estimate),
    every electrolytic's loss (whatever its value, those positions are electrolytics)"""
    df = CAT['bipolar']['dissipation_factor']

    def dcr(name, l, k):
        c = chosen.get(name)
        return c['dcr'] if c else k * l

    def net(x):
        l1, c1, c2, l2, l3, c3, rm, rt, c4, l4, c5, rz, lz, cz = x
        k_i, k_a = sy.K_IRON, sy.K_AIR
        w = [series(L(l1 * 1e-3, dcr('L1', l1, k_i))), shunt(Cdf(c1 * 1e-6, df)),
             shunt(ser(R(rz), L(lz * 1e-3, dcr('Lz', lz, k_i)), Cdf(cz * 1e-6, df)))]
        m = [series(R(rm)), series(Cdf(c2 * 1e-6, df)), shunt(L(l2 * 1e-3, dcr('L2', l2, k_a))),
             series(L(l3 * 1e-3, dcr('L3', l3, k_a))), shunt(C(c3 * 1e-6))]
        t = [series(R(rt)), series(C(c4 * 1e-6)), shunt(L(l4 * 1e-3, dcr('L4', l4, k_a))), series(C(c5 * 1e-6))]
        return w, m, t
    return net


def candidates(name, family, target):
    """stocked parts near the target, one part each (option A): dicts with value, the part, its resistance (coils).
    The nearest few values within -20/+25 % (coils), 16 % (capacitors) or 10 % (resistors), and always the nearest
    stocked value below and above, however far (quint-store's electrolytics jump from 150 to 220 uF); the refit of the
    parts not yet rounded takes up the rest. Every coil of those values: each wire gauge and core is a choice of its own."""
    span = (0.8, 1.25) if family.endswith('coil') else (0.84, 1.16) if family in ('bipolar', 'film') else (0.9, 1.1)
    parts = CAT[family]['parts']
    stocked = sorted({p['value'] for p in parts})
    near = [v for v in stocked if span[0] * target <= v <= span[1] * target]
    values = set(sorted(near, key=lambda v: abs(math.log(v / target)))[:4])
    values |= {max([v for v in stocked if v <= target], default=None), min([v for v in stocked if v >= target], default=None)}
    return [dict(value=p['value'], items=[p], **({'dcr': p['dcr']} if 'dcr' in p else {})) for p in parts if p['value'] in values]


def refit(drv, x, pol, fixed, chosen):
    """system.fit with the fixed parts pinned (bounds 10 ppm wide) and the chosen parts' own losses"""
    lo, hi = list(sy.LO), list(sy.HI)
    for n, v in fixed.items():
        i = IDX[n]
        lo[i], hi[i] = v * (1 - 1e-5), v * (1 + 1e-5)       # 10 ppm: fit() keeps its start 1e-6 inside the bounds
    x0 = [fixed.get(n, min(max(x[i], lo[i] * 1.000001), hi[i] / 1.000001)) for i, (n, _) in enumerate(PARTS)]
    return sy.fit(drv, x0=x0, lo=lo, hi=hi, pols=[pol], net=net_with(chosen))


def round_all(drv, best):
    x, pol = list(best['x']), best['pol']
    fixed, chosen, log = {}, {}, []
    cur = best
    for n in ORDER:
        fam = dict(PARTS)[n]
        target = cur['x'][IDX[n]]
        trials = []
        for c in candidates(n, fam, target):
            f2, c2 = dict(fixed), dict(chosen)
            f2[n], c2[n] = c['value'], c
            b = refit(drv, cur['x'], pol, f2, c2)
            trials.append((b['cost'], c, b))
        if not trials:
            raise RuntimeError('no stocked %s near %.3g' % (n, target))
        # of those within TIE of the best, the cheapest, then the smallest (the same sound for less)
        top = min(t[0] for t in trials)
        _, c, b = min([t for t in trials if t[0] <= top * (1 + TIE)],
                      key=lambda t: (part_eur(t[1]['items']), part_volume_l(t[1]['items'])))
        fixed[n], chosen[n], cur = c['value'], c, b
        log.append(dict(part=n, fitted=round(float(target), 4), chosen=c['value'], items=[p['label'] for p in c['items']],
                        cost=round(b['cost'], 3), level=round(b['level'], 3),
                        tried=[dict(item=t[1]['items'][0]['label'], cost=round(t[0], 3), eur=t[1]['items'][0].get('eur'))
                               for t in sorted(trials, key=lambda t: t[0])]))
    return cur, chosen, log


def tolerance_spread(drv, best, chosen, n=300, seed=1):
    """each part drawn uniformly within its tolerance; the window's deviation (60 Hz-15 kHz) and the level of each draw"""
    rng = np.random.default_rng(seed)
    net = net_with(chosen)
    devs, curves = [], []
    for _ in range(n):
        x = np.array(best['x'], dtype=float)
        for n_, fam in PARTS:
            tol = CAT[fam]['tolerance']
            x[IDX[n_]] *= 1 + rng.uniform(-tol, tol)
        r = sy.run(x, drv, net, best['pol'], angles=sy.WINDOW)
        win = xo.db(sy.pw_mean([r[a]['p'] for a in sy.WINDOW]) / drv['w']['nat']) - best['level']
        curves.append(win)
        m = (sy.F > 60) & (sy.F < 15000)
        devs.append(float(np.abs(win[m]).max()))
    curves = np.array(curves)
    return dict(worst_dev_db=dict(median=round(float(np.median(devs)), 2), p90=round(float(np.percentile(devs, 90)), 2),
                                  max=round(float(np.max(devs)), 2)),
                band_db=dict(lo=np.percentile(curves, 5, axis=0), hi=np.percentile(curves, 95, axis=0)))


def part_eur(items):
    """price of the items (EUR); a part with none listed counts as free here and is reported as unpriced"""
    return sum(p.get('eur', 0.0) for p in items)


def part_volume_l(items):
    v = 0.0
    for p in items:
        s = p['size']
        if 'd' in s:
            v += math.pi * (s['d'] / 2) ** 2 * s['h']
        else:
            v += s['l'] * s['w'] * s['h']
    return v * 1e-6


def walk(ladder, zload, v_in):
    """voltage across and current through every element of one ladder (source first), fed with v_in"""
    zs = [zload]
    for kind, z in reversed(ladder):
        zz = z(sy.F)
        zs.append(zs[-1] + zz if kind == 'series' else 1 / (1 / zs[-1] + 1 / zz))
    zs = zs[::-1]                                   # zs[i]: impedance looking in at element i
    v, i_ = v_in, v_in / zs[0]
    out = []
    for kind, z in ladder:
        zz = z(sy.F)
        if kind == 'series':
            out.append(dict(v=i_ * zz, i=i_))
            v = v - i_ * zz
        else:
            ish = v / zz
            out.append(dict(v=v, i=ish))
            i_ = i_ - ish
    return out


def stresses(x, drv, chosen, v_rms=20.0):
    """per part, a sine of v_rms at the amplifier (20 V = 100 W into 4 ohm) swept over 20 Hz-20 kHz: the most current
    through it (A rms), voltage across it (V rms) and power in it (W); and the same powers for pink noise of 10 W
    (into 4 ohm, 20 Hz-20 kHz, equal power per octave), as music is spread"""
    w, m, t = net_with(chosen)(x)
    _, zin = sy.transfers(x, drv, net=net_with(chosen))
    vt = v_rms * zin / (zin + 0.1)                 # at the terminals, through the amplifier's 0.1 ohm
    el = dict(w=walk(w, drv['w']['z'], vt), m=walk(m, drv['m']['z'], vt), t=walk(t, drv['t']['z'], vt))
    l1, c1, c2, l2, l3, c3, rm, rt, c4, l4, c5, rz, lz, cz = x
    df = CAT['bipolar']['dissipation_factor']
    zc = lambda c, d=0.0: Cdf(c * 1e-6, d)(sy.F)
    zl = lambda l, n: 2j * np.pi * sy.F * l * 1e-3 + (chosen[n]['dcr'] if n in chosen else 0.0)
    comp, notch = el['w'][2]['i'], el['m'][4]['i']
    parts = {
        'L1': (el['w'][0]['i'], el['w'][0]['i'] * zl(l1, 'L1'), np.abs(el['w'][0]['i']) ** 2 * chosen.get('L1', {}).get('dcr', 0)),
        'C1': (el['w'][1]['i'], el['w'][1]['v'], None),
        'Rz': (comp, comp * rz, np.abs(comp) ** 2 * rz),
        'Lz': (comp, comp * zl(lz, 'Lz'), np.abs(comp) ** 2 * chosen.get('Lz', {}).get('dcr', 0)),
        'Cz': (comp, comp * zc(cz, df), None),
        'Rm': (el['m'][0]['i'], el['m'][0]['v'], np.abs(el['m'][0]['i']) ** 2 * rm),
        'C2': (el['m'][1]['i'], el['m'][1]['v'], None),
        'L2': (el['m'][2]['i'], el['m'][2]['v'], None),
        'L3': (el['m'][3]['i'], el['m'][3]['v'], None),
        'C3': (notch, notch * zc(c3), None),
        'Rt': (el['t'][0]['i'], el['t'][0]['v'], np.abs(el['t'][0]['i']) ** 2 * rt),
        'C4': (el['t'][1]['i'], el['t'][1]['v'], None),
        'L4': (el['t'][2]['i'], el['t'][2]['v'], None),
        'C5': (el['t'][3]['i'], el['t'][3]['v'], None)}
    # pink noise of 10 W into 4 ohm, 20 Hz-20 kHz (sound_design.pink_mean), against the sine of v_rms the ladders carry
    pink = (math.sqrt(10.0 * 4.0) / v_rms) ** 2
    out = {}
    for n, (i_, v, pw) in parts.items():
        d = dict(i_max_a=round(float(np.abs(i_).max()), 2), at_hz=int(round(float(sy.F[np.abs(i_).argmax()]))),
                 v_max=round(float(np.abs(v).max()), 1))
        if pw is not None:
            d.update(p_sine_w=round(float(pw.max()), 1), p_pink10_w=round(pink * sd.pink_mean(sy.F, pw), 2))
        out[n] = d
    p_in = np.real(np.abs(vt) ** 2 / np.conj(zin))
    out['_total'] = dict(p_pink10_w=round(pink * sd.pink_mean(sy.F, p_in), 2), basis='sine of %g V rms at the amplifier; pink '
                         'noise of 10 W into 4 ohm (20 Hz-20 kHz)' % v_rms)
    return out


# Jantzen publishes no saturation current for these coils, and no shop does. Jantzen lists L1 (000-5176) and Lz
# (000-5241) as "Iron Core Wire Coils with Discs" (quint-store: H-Kern; Parts Express: "P-Core"), and with them the
# 1.0 mH 000-5117: all 1.4 mm wire, all 46 mm tall. The one independent measurement found (MTG Designs, "Inductor
# testing", parts 1-3) is of that 1.0 mH coil, bought as a Jantzen "1.0mH 15 gauge P-Core", in series with a 4 ohm load,
# swept with a sine up to 1200 W: 0.5 % distortion (mostly the 3rd harmonic, the core's hysteresis) at 50.5 V, about
# 12.3 A rms; high harmonics still low in the 1200 W sweep (67.9 V, 16.6 A rms through 4 + 0.095 ohm), "not really
# reaching saturation". On one core the flux goes with sqrt(L) x I, so a coil of L mH reaches the same flux at
# sqrt(1.0 / L) of the current (MTG measured 0.72-0.73 per doubling on one family of steel-cored coils; sqrt(1/2) =
# 0.71). Not one core, though (corrected 2026-12-24): Jantzen's list gives each coil's iron, 0.252 kg on the measured
# 1.0 mH (and every value to 4.7 mH but 2.7), 0.325 kg on the 5.6 to 15 mH, L1 and Lz. A wider core of the same
# material and height reaches the same flux at more current (about 1.2 x for 29 % more iron, if all its widths grow
# alike), so the scaled figures below should still be lower bounds; that is reasoned, not measured, and the material
# is assumed unchanged since MTG's test.
IRON_TEST = dict(source='https://www.mtg-designs.com/tips-tricks-tests/inductor-testing', coil='Jantzen P-core 1.0 mH 15 AWG',
                 mh=1.0, i_no_saturation_a=16.6, i_thd05_a=12.3)
IRON_PARTS = ('L1', 'Lz')
# where each resistor and iron coil sits in the walked ladders (walk): ladder, element
RESISTOR_AT = dict(Rz=('w', 2), Rm=('m', 0), Rt=('t', 0))
COIL_AT = dict(L1=('w', 0), Lz=('w', 2))
# the sine duty is worked for the ceiling for test tones and sweeps, a 60 W sine into 4 ohm (sound_design.LIMIT_CAP: the
# owner's choice of 2026-12-26; earlier that day the owner's amplifier's 41.2 V, before it a 200 W amplifier's 28.3 V).
# cap=sound_design.AMP_CAP gives the duty at the amplifier's full voltage instead. The speaker's power rating is the
# pink-noise one below (power_rating).


def ladders(x, drv, chosen, v=1.0):
    """every element of the three ladders (with the stocked parts) walked with v volts rms at the amplifier (a number,
    or one per frequency of F), through the 0.1 ohm of cable; also the drivers' voltages per amplifier volt and the
    speaker's input impedance (system.transfers)"""
    net = net_with(chosen)
    w, m, t = net(x)
    h, zin = sy.transfers(x, drv, net=net)
    vt = v * zin / (zin + 0.1)
    return dict(w=walk(w, drv['w']['z'], vt), m=walk(m, drv['m']['z'], vt), t=walk(t, drv['t']['z'], vt)), h, zin


def held(x, drv, chosen, cap=None):
    """the loudest sine at each frequency: the amplifier voltage held to the first limit reached (sound_design.limits,
    with these parts: woofer and radiator travel, woofer power, mid travel, the mid's and the tweeter's shares of
    SICA's 120 W for the whole coax, and the cap: the test-tone ceiling by default). Returns the voltage, the limits'
    names, which one holds at each frequency, and every element of the three ladders walked at that voltage."""
    lim = sd.limits(drv, dict(x=x), drv['w']['sim'], net=net_with(chosen), cap=cap)
    names = list(lim)
    v, first = sd.envelope(lim)
    el, _, _ = ladders(x, drv, chosen, v)
    return v, names, first, el


def resistor_duty(x, drv, chosen, cap=None):
    """each resistor's heaviest heat from a sine at every frequency, held as held() holds it, against its rating"""
    v, names, first, el = held(x, drv, chosen, cap)
    out = {}
    for n, (lad, k) in RESISTOR_AT.items():
        pw = np.abs(el[lad][k]['i']) ** 2 * x[IDX[n]]
        j = int(np.argmax(pw))
        out[n] = dict(p_max_w=round(float(pw[j]), 1), at_hz=int(round(float(sy.F[j]))), limit=names[first[j]],
                      rated_w=CAT[dict(PARTS)[n]]['watts'])
    out['_basis'] = 'sine at each frequency, held to the first driver limit and to %s' % (cap or sd.LIMIT_CAP)['basis']
    return out


def coil_duty(x, drv, chosen, cap=None):
    """the iron coils' heaviest duty: the most current through each with a sine at every frequency, held as held()
    holds it; against the MTG result scaled to the coil's inductance (IRON_TEST)"""
    v, names, first, el = held(x, drv, chosen, cap)
    cur = {n: np.abs(el[lad][k]['i']) for n, (lad, k) in COIL_AT.items()}
    out = {}
    for n in IRON_PARTS:
        i, k = cur[n], int(np.argmax(cur[n]))
        s = math.sqrt(IRON_TEST['mh'] / chosen[n]['value'])
        lo = sy.F < 60
        out[n] = dict(mh=chosen[n]['value'], i_max_a=round(float(i[k]), 2), i_max_peak_a=round(float(i[k]) * math.sqrt(2), 2),
                      at_hz=int(round(float(sy.F[k]))), amp_volts=round(float(v[k]), 1), limit=names[first[k]],
                      i_max_below_60hz_a=round(float(i[lo].max()), 2),
                      i_no_saturation_a=round(IRON_TEST['i_no_saturation_a'] * s, 2), i_thd05_a=round(IRON_TEST['i_thd05_a'] * s, 2),
                      margin=round(IRON_TEST['i_no_saturation_a'] * s / float(i[k]), 2))
    out['_basis'] = ('sine at each frequency, held to the first driver limit and to %s; A rms unless peak. '
                     'i_no_saturation_a and i_thd05_a: %s (%s) scaled by sqrt(%.1f mH / L): a lower bound if the larger core (0.325 kg of iron against 0.252) saturates no sooner (parts_round.IRON_TEST)'
                     % ((cap or sd.LIMIT_CAP)['basis'], IRON_TEST['coil'], IRON_TEST['source'], IRON_TEST['mh']))
    return out



# The speaker's power rating (owner, 2026-12-26: "for the power rating you need to consider the distribution of wattage
# as per the power limits imposed by crossover"), rated the way SICA rates the coax: SICA's "Rated Power AES"
# (Z002810.pdf page 1: 2 h, "pink noise signal, 6dB crest factor", free air, power on the rated Zmin; AES2 is the
# pink-noise method the name refers to). IEC 60268-5's rated noise power states the watts on the rated impedance.
# Here: pink noise, equal power per octave over sound_design.AES_BAND_HZ (20 Hz-20 kHz; SICA states no band), with
# SICA's 6 dB crest factor, at the amplifier; the stocked crossover shares it out (walked as held() walks a sine, one
# volt in). The limits: each driver's terminal rms voltage against its rated power (the woofer against SB's 60 W on
# 4 ohm, 15.5 V; the coax's mid and tweeter against their shares of SICA's 120 W, sound_design.coax_volts), each
# resistor's mean heat against its catalogue watts, and (fix round 2 of 2026-12-26) the radiators' peak travel against
# their published mechanical limit (SB: Xmech +-11 mm, datasheets/passive_radiators.json; the full limit, not the 80 %
# the bass study counts as usable). The first one reached, in watts on the 4 ohm nominal (V^2 / 4 ohm) rounded down to
# 10 W, is the most the parts allow; the rating itself is the owner's (RATED_W_4OHM), under it, and every part's share
# is given at the rating. The woofer's mechanical limit is not published (SB gives its linear coil travel,
# 13 mm p-p, which is its Xmax), so its travel at the rating is reported, not limited. Beside the rating, not in it:
# the iron coils' peak current against their no-saturation point as a peak (a reasoned bound), the woofer's Xmax and
# the radiators' usable travel (distortion, not heat), the real power drawn, and the amplifier's clipping with a
# 6 dB-crest signal. Peaks are taken as twice the rms (PEAKS_NOTE). No library computes a passive network's noise duty
# (prior art checked: AES2, IEC 60268-5; VituixCAD's and XSim's power plots are sine only), so the model's own walk is
# used.
NOISE_CREST = 2.0             # 6 dB crest factor: peak = 2 x rms (SICA's AES test signal, Z002810.pdf page 1)
NOMINAL_OHM = 4.0             # watts stated as V^2 on the 4 ohm nominal
RATING_STEP_W = 10.0          # the most the parts allow, rounded down to a multiple of this
# the speaker's power rating, watts of that pink noise on the 4 ohm nominal: the owner's decision of 2026-12-26,
# verbatim "decided: max rated watts: 120" (power_rating checks that the parts allow it)
RATED_W_4OHM = 120.0
PEAKS_NOTE = ('peaks taken as twice the rms, the 6 dB crest factor at the amplifier; after the box\'s and the coil '
              'branches\' filtering the peaks are likely higher, so the travel figures and the coils\' peak margins are '
              'probably optimistic (reasoned, not measured)')


def radiator_xmech_mm():
    """the radiators' published mechanical limit, one way (bass_options.radiators, from datasheets/passive_radiators.json:
    SB's Xmech for the SB20PFCR-00)"""
    return [p for p in bo.radiators() if p['model'] == sy.PR_MODEL][0]['xmech_mm']


def noise_duty(x, drv, chosen, band=sd.AES_BAND_HZ):
    """pink noise over band, one volt rms at the amplifier, through the stocked parts: per volt^2, each driver's
    terminal mean-square voltage, each resistor's mean heat (W), each iron coil's mean-square current (A^2), the real
    power drawn (W), and each cone's mean-square travel (mm rms, squared; sound_design.travel_per_volt)"""
    el, h, zin = ladders(x, drv, chosen)
    pm = lambda q: sd.pink_mean(sy.F, q, band)
    vt = zin / (zin + 0.1)
    tr = sd.travel_per_volt(drv, h, drv['w']['sim'])
    return dict(v2={n: pm(np.abs(h[k]) ** 2) for k, n in enumerate(('woofer', 'mid', 'tweeter'))},
                heat={n: pm(np.abs(el[lad][k]['i']) ** 2 * x[IDX[n]]) for n, (lad, k) in RESISTOR_AT.items()},
                i2={n: pm(np.abs(el[lad][k]['i']) ** 2) for n, (lad, k) in COIL_AT.items()},
                p_in=pm(np.abs(vt) ** 2 * np.real(1 / zin)),
                travel2={n: pm((t / math.sqrt(2)) ** 2) for n, (t, _) in tr.items()},
                travel_limit_mm={n: lim for n, (_, lim) in tr.items()})


def noise_limits(x, drv, chosen, band=sd.AES_BAND_HZ):
    """the amplifier voltage (pink noise over band, rms) at which each limit on what the parts allow is reached,
    first reached first: each driver's and each resistor's heat, and the radiators' published mechanical limit (peak
    travel, NOISE_CREST x its rms); and the noise duty per volt^2 behind them (noise_duty)"""
    d, c = noise_duty(x, drv, chosen, band), sd.coax_volts()
    of = dict(woofer=('%.0f W on 4 ohm: %.1f V' % (sd.RATED_W['woofer'], bo.V_RATED), bo.V_RATED ** 2, d['v2']['woofer']),
              mid=('share of SICA\'s %.0f W: %.1f V' % (sd.RATED_W['coax'], c['mid_v']), c['mid_v'] ** 2, d['v2']['mid']),
              tweeter=('share of SICA\'s %.0f W: %.1f V' % (sd.RATED_W['coax'], c['tweeter_v']), c['tweeter_v'] ** 2,
                       d['v2']['tweeter']))
    for n in RESISTOR_AT:
        w = CAT[dict(PARTS)[n]]['watts']
        of[n] = ('%g W' % w, w, d['heat'][n])
    out = {n: dict(limit=lab, kind='heat', volts=math.sqrt(lim / q)) for n, (lab, lim, q) in of.items()}
    xm = radiator_xmech_mm()
    out['radiators'] = dict(limit='Xmech %g mm one way (SB), peak travel' % xm, kind='mechanical',
                            volts=xm / (NOISE_CREST * math.sqrt(d['travel2']['radiator'])))
    return {n: out[n] for n in sorted(out, key=lambda k: out[k]['volts'])}, d


def power_rating(x, drv, chosen, rated=None):
    """the speaker's power rating (the owner's, RATED_W_4OHM, unless rated is given) against how the stocked
    crossover shares out pink noise (see the comment above): the most the parts allow (the first limit reached,
    rounded down to 10 W) and every limit in order, whether the rating sits inside it and by what margin, each part's
    share at the rating, the coils' peaks, the real power, the travel under the same noise (band from 20 Hz and from
    30 Hz) and the amplifier's clipping"""
    w4 = lambda v: v * v / NOMINAL_OHM
    lim, d = noise_limits(x, drv, chosen)
    first = next(iter(lim))
    allow = RATING_STEP_W * math.floor(w4(lim[first]['volts']) / RATING_STEP_W)
    rated = RATED_W_4OHM if rated is None else rated
    v = math.sqrt(rated * NOMINAL_OHM)
    c = sd.coax_volts()
    at = dict(woofer=dict(volts=round(v * math.sqrt(d['v2']['woofer']), 2), w_4ohm=round(w4(v * math.sqrt(d['v2']['woofer'])), 1),
                          limit_w=sd.RATED_W['woofer']),
              mid=dict(volts=round(v * math.sqrt(d['v2']['mid']), 2), limit_volts=round(c['mid_v'], 1)),
              tweeter=dict(volts=round(v * math.sqrt(d['v2']['tweeter']), 2), limit_volts=round(c['tweeter_v'], 1)),
              coax_w_on_zmin=round(v * v * (d['v2']['mid'] + d['v2']['tweeter']) / c['zmin_ohm'], 1),
              coax_zmin_ohm=round(c['zmin_ohm'], 2),
              radiators=dict(peak_mm=round(NOISE_CREST * v * math.sqrt(d['travel2']['radiator']), 2),
                             usable_mm=round(d['travel_limit_mm']['radiator'], 1), xmech_mm=radiator_xmech_mm()))
    for n in RESISTOR_AT:
        at[n] = dict(w=round(v * v * d['heat'][n], 1), rated_w=CAT[dict(PARTS)[n]]['watts'])
    coils = {}
    for n in IRON_PARTS:
        sat_pk = IRON_TEST['i_no_saturation_a'] * math.sqrt(IRON_TEST['mh'] / chosen[n]['value']) * math.sqrt(2)
        irms = math.sqrt(d['i2'][n])
        coils[n] = dict(i_rms_a=round(v * irms, 2), i_peak_a=round(NOISE_CREST * v * irms, 2), i_no_saturation_peak_a=round(sat_pk, 2),
                        reached_at_w_4ohm=round(w4(sat_pk / (NOISE_CREST * irms)), 0))

    def travel(band):
        dd = noise_duty(x, drv, chosen, band)
        out = {}
        for n, key in (('woofer', 'woofer_xmax'), ('radiator', 'radiator_usable')):
            vv = dd['travel_limit_mm'][n] / (NOISE_CREST * math.sqrt(dd['travel2'][n]))
            out[key + '_volts'], out[key + '_w_4ohm'] = round(vv, 1), round(w4(vv), 0)
        return out
    lim30, _ = noise_limits(x, drv, chosen, (30.0, sd.AES_BAND_HZ[1]))
    f30, s30 = list(lim30)[:2]
    clip = sd.AMP_V * math.sqrt(2) / NOISE_CREST
    return dict(
        definition='pink noise, equal power per octave over %g Hz-%g kHz, with a 6 dB crest factor (peaks twice the rms), '
                   'at the amplifier, as SICA rates the coax (SICA\'s "Rated Power AES", Z002810.pdf page 1: pink noise, '
                   '6 dB crest factor, power on the rated Zmin; SICA states no band); watts as V^2 on the %g ohm nominal '
                   '(IEC 60268-5: rated noise power on the rated impedance). The stocked crossover shares it out; each '
                   'driver\'s terminal voltage and each resistor\'s heat against its own rating, and the radiators\' peak '
                   'travel against their published mechanical limit; the first reached, rounded down to %g W, is the most '
                   'the parts allow. The rating is the owner\'s, under it (2026-12-26: "decided: max rated watts: 120")'
                   % (sd.AES_BAND_HZ[0], sd.AES_BAND_HZ[1] / 1000, NOMINAL_OHM, RATING_STEP_W),
        rated_w_4ohm=int(rated) if rated == int(rated) else rated, rated_volts=round(v, 2),
        rated_by='the owner, 2026-12-26: "decided: max rated watts: 120"' if rated == RATED_W_4OHM else 'given',
        parts_allow_w_4ohm=int(allow), margin=round(allow / rated, 2), inside=bool(rated <= allow),
        first_limit=first, first_limit_w_4ohm=round(w4(lim[first]['volts']), 1),
        limits={n: dict(limit=q['limit'], kind=q['kind'], volts=round(q['volts'], 1), w_4ohm=round(w4(q['volts']), 0))
                for n, q in lim.items()},
        at_rating=at, coils_at_rating=coils, real_power_w=round(v * v * d['p_in'], 0),
        travel=dict(from_20hz=travel(sd.AES_BAND_HZ), from_30hz=travel((30.0, sd.AES_BAND_HZ[1])),
                    woofer_at_rating=dict(peak_mm=round(NOISE_CREST * v * math.sqrt(d['travel2']['woofer']), 1),
                                          xmax_mm=d['travel_limit_mm']['woofer'],
                                          xmech='not published: SB gives the linear coil travel, 13 mm p-p (its Xmax), '
                                                'and no mechanical limit'),
                    note='band-limited pink noise of the same rms, its peaks twice the rms: the amplifier voltage and watts '
                         'at which the woofer reaches its Xmax and the radiators their usable travel (80 %% of Xmech, the '
                         'bass study\'s margin): distortion, not heat. The radiators\' Xmech itself is a limit on what the parts allow '
                         '(limits); the woofer\'s peak travel at the rating, noise from %g Hz, is woofer_at_rating'
                         % sd.AES_BAND_HZ[0]),
        from_30hz=dict(first_limit=f30, first_limit_w_4ohm=round(w4(lim30[f30]['volts']), 1),
                       second_limit=s30, second_limit_w_4ohm=round(w4(lim30[s30]['volts']), 1),
                       note='the same limits with the noise from 30 Hz'),
        peaks_note=PEAKS_NOTE,
        amplifier_clips=dict(volts=round(clip, 2), w_4ohm=round(w4(clip), 1),
                             note='%s: %.1f V rms sine, so %.1f V peak; a 6 dB-crest signal reaches that peak at %.2f V rms'
                                  % (sd.AMP['name'], sd.AMP_V, sd.AMP_V * math.sqrt(2), clip)))


def bom(chosen):
    """the bill of materials, with each part's price (EUR) and shop page"""
    out = []
    for n, fam in PARTS:
        c = chosen[n]
        out.append(dict(part=n, family=fam, value=c['value'], unit=CAT[fam]['unit'], items=[dict(label=p['label'], value=p['value'],
                    size=p['size'], eur=p.get('eur'), source=p.get('source', CAT[fam].get('source'))) for p in c['items']],
                    dcr=c.get('dcr'), tolerance=CAT[fam]['tolerance']))
    return out


def main(write=True):
    """write: parts_bom.json and chart 19 (the tests call it with write=False)"""
    drv = sy.drivers()
    best = sy.fit(drv)
    base = sy.summary(best, drv)
    rounded, chosen, log = round_all(drv, best)
    summ = sy.summary(rounded, drv, net=net_with(chosen))
    stress = stresses(rounded['x'], drv, chosen)
    duty = coil_duty(rounded['x'], drv, chosen)
    heat = resistor_duty(rounded['x'], drv, chosen)
    rating = power_rating(rounded['x'], drv, chosen)
    spread = tolerance_spread(drv, rounded, chosen)
    items = [p for c in chosen.values() for p in c['items']]
    out = dict(
        note='The fitted crossover rounded to stocked parts (analysis/parts_catalogue.json), one part at a time with a refit '
             'of the rest, one stocked part per position; real coil resistances and capacitor ESR.',
        fitted=dict(level_db=round(best['level'], 2), window_rms_db=base['window_rms_db'], window_dev_db=base['window_dev_db'],
                    z_min_ohm=base['z_min_ohm'], x=[round(float(v), 4) for v in best['x']]),
        rounded=dict(level_db=round(rounded['level'], 2), window_rms_db=summ['window_rms_db'], window_dev_db=summ['window_dev_db'],
                     z_min_ohm=summ['z_min_ohm'], x=[round(float(v), 4) for v in rounded['x']], pol=list(rounded['pol'])),
        steps=log, parts=bom(chosen), stress=stress, iron_coils=duty, resistors=heat, power_rating=rating, parts_count=len(items),
        parts_volume_l=round(sum(part_volume_l([p]) for p in items), 3),
        price=dict(eur_per_speaker=round(part_eur(items), 2), eur_pair=round(2 * part_eur(items), 2),
                   basis='the parts above at the prices in parts_catalogue.json (quint-store, incl. VAT, 2026-12-24; the 50 W '
                         'resistor RS Ireland, indicative); no shipping, wire, board or the resistor\'s plate',
                   unpriced=[p['label'] for p in items if p.get('eur') is None]),
        tolerance=dict(spread['worst_dev_db'], basis='%d draws, each part uniform within its tolerance' % 300))
    if write:
        with open(os.path.join(HERE, 'parts_bom.json'), 'w', encoding='utf-8') as fh:
            json.dump(out, fh, indent=1)
        chart(drv, best, rounded, chosen, spread, out)
    return out, drv, best, rounded, chosen, spread


def chart(drv, best, rounded, chosen, spread, out):
    """chart 19: the window response and the load, fitted against rounded, with the parts' tolerance spread"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import sound_design as sd
    F = sy.F
    r0 = sy.run(best['x'], drv, None, best['pol'], angles=sy.WINDOW)
    r1 = sy.run(rounded['x'], drv, net_with(chosen), rounded['pol'], angles=sy.WINDOW)
    win = lambda r, lev: xo.db(sy.pw_mean([r[a]['p'] for a in sy.WINDOW]) / drv['w']['nat']) - lev
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.2))
    a1.fill_between(F, spread['band_db']['lo'], spread['band_db']['hi'], color='#f47230', alpha=0.18, linewidth=0,
                    label='tolerance spread (5-95 %)')
    a1.plot(F, win(r0, best['level']), color=sd.INK2, linewidth=1.4, linestyle=(0, (4, 2)), label='fitted values')
    a1.plot(F, win(r1, rounded['level']), color='#257de0', linewidth=1.9, label='stocked parts')
    sd.style(a1, 'Listening window (0-30 deg), over the box\'s own bass roll-off', 'dB', (20, 20000), (-6, 4))
    a1.legend(frameon=False, fontsize=9, loc='lower left', labelcolor=sd.INK)
    a2.plot(F, np.abs(r0['0']['zin']), color=sd.INK2, linewidth=1.4, linestyle=(0, (4, 2)), label='fitted values')
    a2.plot(F, np.abs(r1['0']['zin']), color='#257de0', linewidth=1.9, label='stocked parts')
    a2.axhline(sy.Z_MIN, color='#c0392b', linewidth=0.8, linestyle=(0, (3, 3)))
    sd.style(a2, 'Load on the amplifier: lowest %.2f ohm (fitted %.2f)' % (out['rounded']['z_min_ohm'], out['fitted']['z_min_ohm']),
             'ohm', (20, 20000), (0, 30))
    a2.legend(frameon=False, fontsize=9, loc='upper right', labelcolor=sd.INK)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'charts', '19_stocked_parts.png'), dpi=110)
    plt.close(fig)


if __name__ == '__main__':
    out = main()[0]
    print(json.dumps({k: out[k] for k in ('fitted', 'rounded', 'parts_count', 'parts_volume_l', 'tolerance', 'price',
                                          'resistors')}, indent=1))
    for s in out['steps']:
        print(s)
