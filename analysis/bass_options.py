"""bass_options.py - which passive radiators, how many, how heavy: the woofer box options compared.

For every woofer in bass_pr.WOOFERS (the owner's SB23MFCL45-4; the plan's SB23NRXS45-4; SB23NBACS45-4 and SB23CACS45-4,
the owner's before it) and every radiator with complete maker data (datasheets/passive_radiators.json), two radiators go in the
50 L box. Their added mass is swept; the mass kept is the one giving the deepest bass whose response nowhere rises more
than HUMP_DB above its level at 150 Hz (a flat alignment, no bass hump). Then, for that tuning: the -3/-6/-10 dB
points, and the loudest the box can play at each frequency before the woofer reaches its Xmax, a radiator reaches its
usable travel, or the woofer its rated power.

Claude's calls (stated in the note): Ql 10 (an airtight box; WinISD's default is 7); usable radiator travel = the
published linear Xmax, or 80 % of the published mechanical limit where only that is given; half space (on the floor,
away from walls); levels calibrated to each data sheet's measured sensitivity (the T/S model reads 1.2-1.3 dB high).

Run: python analysis/bass_options.py   -> analysis/bass_options.json (charts: sound_design.py)
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bass_pr as bp

ROOT = os.path.dirname(HERE)
VB_L, N_PR, QL = 50.0, 2, 10.0
HUMP_DB = 0.5
F = np.logspace(math.log10(10), math.log10(300), 600)
USABLE_OF_XMECH = 0.8


def v_rated(drv):
    """a woofer's rated power on the nominal 4 ohm as a voltage, rms: 60 W 15.5 V, 150 W 24.5 V"""
    return math.sqrt(drv['P_rated_W'] * 4.0)


def radiators():
    out = []
    for p in json.load(open(os.path.join(ROOT, 'datasheets', 'passive_radiators.json'), encoding='utf-8')):
        if not p['data_status'].startswith('read_from'):
            continue
        if None in (p['sd_cm2'], p['mms_supplied_g'], p['cms_mm_per_n']):
            continue
        mech = p.get('xmech_one_way_mm') or (p['xmech_pp_mm'] / 2 if p.get('xmech_pp_mm') else None)
        lin = p.get('xmax_one_way_mm')
        if lin is not None and 'mechanical' in (p.get('xmax_note') or '').lower() and mech is None:
            mech, lin = lin, None                        # Purifi calls its mechanical limit "Xmax"
        if lin is not None:
            travel, basis = lin, 'linear Xmax'
        elif mech is not None:
            travel, basis = USABLE_OF_XMECH * mech, '80% of mechanical limit'
        else:
            continue
        out.append(dict(model=p['model'].split(' (')[0].split(',')[0], maker=p['manufacturer'], sd_cm2=p['sd_cm2'],
                        mms0_g=p['mms_supplied_g'], cms_mm_per_n=p['cms_mm_per_n'],
                        qms=p['qms'] if p['qms'] else 5.0, qms_assumed=not p['qms'], travel_mm=travel,
                        travel_basis=basis, xmech_mm=mech, frame=p['outer_frame_mm'], shape=p['shape'],
                        max_added_g=p['max_added_mass_g'], price=p['price']))
    return out


def edge(f, y, level):
    """Lowest frequency above which the response stays above `level` (dB)."""
    below = np.where(y < level)[0]
    return float(f[below[-1] + 1]) if len(below) else float(f[0])


def evaluate(pr, added_g, drv=bp.WOOFER):
    prm = dict(sd_cm2=pr['sd_cm2'], mms_g=pr['mms0_g'] + added_g, cms_mm_per_n=pr['cms_mm_per_n'], qms=pr['qms'])
    r = bp.simulate(drv, VB_L, prm, N_PR, F, ql=QL, volts=2.83)
    ref = float(np.interp(150.0, F, r['spl_half_db']))
    rel = r['spl_half_db'] - ref
    k_p = v_rated(drv) / 2.83
    k = np.minimum.reduce([np.full(F.shape, k_p), drv['Xmax_mm'] / r['xd_mm'],
                           pr['travel_mm'] / r['xp_mm']])
    limit = np.select([k == k_p, k == drv['Xmax_mm'] / r['xd_mm']], ['power', 'woofer'], 'radiator')
    return dict(r=r, rel=rel, ref=ref, hump=float(rel[F < 150].max()), f3=edge(F, rel, -3), f6=edge(F, rel, -6),
                f10=edge(F, rel, -10), max_spl=r['spl_half_db'] + 20 * np.log10(k), limit=limit, fb=r['fb'],
                mmp_g=pr['mms0_g'] + added_g)


def best_tuning(pr, drv=bp.WOOFER):
    best = None
    for added in np.arange(0.0, 1500.1, 5.0):
        e = evaluate(pr, added, drv)
        if e['hump'] <= HUMP_DB and (best is None or e['f3'] < best[1]['f3']):
            best = (added, e)
    return best


def sealed(drv=bp.WOOFER):
    r = bp.simulate(drv, VB_L, None, 0, F, ql=QL, volts=2.83)
    rel = r['spl_half_db'] - float(np.interp(150.0, F, r['spl_half_db']))
    k = np.minimum(v_rated(drv) / 2.83, drv['Xmax_mm'] / r['xd_mm'])
    return dict(r=r, rel=rel, f3=edge(F, rel, -3), f6=edge(F, rel, -6), f10=edge(F, rel, -10),
                max_spl=r['spl_half_db'] + 20 * np.log10(k))


def at(y, q):
    return round(float(np.interp(q, F, y)), 1)


def main():
    rows, curves = [], {}
    for wname, drv in bp.WOOFERS.items():
        cal = drv['sens_2v83_db'] - float(bp.simulate(drv, VB_L, None, 0, np.array([400.0]), ql=math.inf)['spl_half_db'][0])
        s = sealed(drv)
        curves[(wname, 'sealed 50 L')] = s
        rows.append(dict(woofer=wname, model='sealed 50 L (no radiators)', f3=round(s['f3'], 1), f6=round(s['f6'], 1),
                         f10=round(s['f10'], 1), max_spl_db={q: round(at(s['max_spl'], q) + cal, 1) for q in (25, 30, 40, 50, 80)}))
        for pr in radiators():
            bt = best_tuning(pr, drv)
            if bt is None:
                rows.append(dict(woofer=wname, model=pr['model'], note='no flat tuning found'))
                continue
            added, e = bt
            curves[(wname, pr['model'])] = e
            lim = {q: str(e['limit'][np.argmin(abs(F - q))]) for q in (25, 30, 40, 50, 80)}
            rows.append(dict(woofer=wname, model=pr['model'], maker=pr['maker'], shape=pr['shape'], frame_mm=pr['frame'],
                             sd_cm2=pr['sd_cm2'], vd_each_cm3=round(pr['sd_cm2'] * pr['travel_mm'] / 10, 0),
                             travel_mm=round(pr['travel_mm'], 1), travel_basis=pr['travel_basis'],
                             added_mass_each_g=float(added), mmp_each_g=round(e['mmp_g'], 0),
                             max_added_published_g=pr['max_added_g'], fb_hz=round(e['fb'], 1),
                             f3=round(e['f3'], 1), f6=round(e['f6'], 1), f10=round(e['f10'], 1),
                             hump_db=round(e['hump'], 2), qms=pr['qms'], qms_assumed=pr['qms_assumed'],
                             max_spl_db={q: round(at(e['max_spl'], q) + cal, 1) for q in (25, 30, 40, 50, 80)},
                             limited_by=lim, price=pr['price']))
    json.dump(dict(box_l=VB_L, n_pr=N_PR, ql=QL, hump_db=HUMP_DB, v_rated={n: round(v_rated(d), 2) for n, d in bp.WOOFERS.items()},
                   note='max_spl_db: half space, 1 m, levels calibrated to each data sheet\'s measured sensitivity', rows=rows),
              open(os.path.join(HERE, 'bass_options.json'), 'w'), indent=1)
    for r in rows:
        print('%-13s %-22s F3 %5s F6 %5s F10 %5s  add %5s g  fb %5s  maxSPL 25/30/40/50 %s  %s' % (
            r['woofer'], r['model'][:22], r.get('f3'), r.get('f6'), r.get('f10'), r.get('added_mass_each_g', '-'),
            r.get('fb_hz', '-'), [r['max_spl_db'][q] for q in (25, 30, 40, 50)] if 'max_spl_db' in r else '-',
            [r['limited_by'][q] for q in (25, 30, 40)] if 'limited_by' in r else ''))
    return rows, curves


if __name__ == '__main__':
    main()
