"""board_layout.py - the two printed crossover boards: where each stocked part sits, its outline and its value recessed
into the board, the cable-tie slots, the wire holes, the feet; and the checks (parts apart, coils apart or at right
angles, feet reachable, the boards where box_layout.py puts them). Pure Python: build_board.py (Blender) makes the
solids from box/board_layout.json, which this writes, with box/drawings/B09_boards.png.

Owner (2026-12-23): "design a 3d printed crossover board with embossed component spec and shape indication and with feet
connected to the enclosure board with antivibration screw-through pads" (M3 x 6.6 grommets); "not raised on the surface
but embossed under the surface". The parts: analysis/parts_bom.json (stocked values, sizes from the shops' pages).

Rulings (mine; docs/superpowers/plans/2026-12-23-box-and-crossover-board.md): two boards, not one: the woofer's network (board W) and the coax's
(board C), each passes the woofer's Ø205 cut-out with its parts on (service), the woofer's heavy iron coils away from the
coax's air coils. Both on the back panel's inner face above the upper brace, C above W, installed before the top goes
on. Coils: any two closer than 100 mm (centres) have their axes at right angles and 15 mm between their bodies
(Gravesen, coils.htm: no change at 10 cm; stacked coils +15 % / -10 %); 50 mm from the aluminium heat sink plate (same
source: a cored coil beside aluminium lost 14.5 %). The 50 W resistor is not on a board: it is on that plate.
The boards print face down (markings on the bed: crisp, no supports); feet and ribs rise from the back.
Text: DejaVu Sans Bold (shipped with matplotlib; Bitstream Vera licence, which allows its use in made things), drawn
by matplotlib's TextPath and turned into outlines with shapely.

Coordinates on a board: u from its left edge as seen from the front of the box (from inside, looking at the back
panel), v from its bottom edge, z off its face (towards the baffle).

Prior art checked: printed crossover plates on Printables / MakerWorld (zip-tie posts, 3 mm screws) and diyAudio threads
(zip ties, PETG near heat), from the parts research; the Hershey stroke fonts (would need a download); KiCad (a printed
plate is not a PCB; its footprint libraries do not cover loudspeaker coils). Glyphs from matplotlib + shapely are a few
lines of glue.
"""
import functools
import json
import math
import os
import sys

from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import affinity
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402

BOM = json.load(open(os.path.join(HERE, '..', 'analysis', 'parts_bom.json'), encoding='utf-8'))
FONT = FontProperties(family='DejaVu Sans', weight='bold')

PLATE_T = 4.0                 # the board
RIM_W, RIM_H = 3.0, 8.0       # a rim round the edge, under it (towards the MDF): it hangs on a wall, so its weight
#                               bends it in its own plane, and the rim is enough (no middle rib, which would cross holes)
MARK_DEPTH = 0.6              # outlines and text, cut into the face
GROOVE_W, GROOVE_GAP = 1.0, 0.5   # an outline: a groove 1 mm wide, 0.5 mm outside the part
TEXT_SIZE, TEXT_SMALL = 6.0, 5.0  # font size (cap height 4.4 / 3.6 mm, strokes 1.05 / 0.87 mm)
SIZES = (6.0, 5.0, 4.0)       # tried in turn for a part's text, inside its outline (size 4: strokes 0.7 mm)
LEAD_D = 2.5                  # lead holes
SLOT = (4.5, 2.0)             # cable-tie slots: ties up to 3.6 mm wide
SLOT_OUT = 3.0                # a slot's centre this far outside the part
WIRE_D = 4.5                  # holes for the wires that leave the board: the coax cords pass the cable guide at up to 4.18 mm
COIL_FAR, COIL_GAP, ALU_GAP = 100.0, 15.0, 50.0
FOOT_KEEP = 8.0               # no part within this of a foot's axis: the screwdriver goes straight down to it
EDGE = 3.0                    # parts this far inside the board's edge

# where each part sits. Coils by hand (their spacing and axes matter): board, axis ('n' normal to the board: a flat
# coil; 'u' / 'v' along the board), centre (u, v). The other parts: ('auto', board, anchor (u, v)): placed largest first
# at the free spot nearest the anchor, along u or v, its outline, slots, lead holes and text clear of everything placed.
PLACE = {
    'Lz':  ('W', 'u', (44.0, 52.0)),
    'L1':  ('W', 'n', (166.0, 50.0)),
    'C1':  ('auto', 'W', (95.0, 50.0)),
    'Cza': ('auto', 'W', (115.0, 55.0)),
    'Czb': ('auto', 'W', (115.0, 20.0)),
    'L2':  ('C', 'n', (45.0, 84.0)),
    'L3':  ('C', 'u', (103.0, 90.0)),
    'L4':  ('C', 'v', (165.0, 100.0)),
    'C2':  ('auto', 'C', (45.0, 30.0)),
    'Rma': ('auto', 'C', (100.0, 35.0)),
    'Rmb': ('auto', 'C', (118.0, 35.0)),
    'C3a': ('auto', 'C', (60.0, 15.0)),
    'C3b': ('auto', 'C', (60.0, 15.0)),
    'R3':  ('auto', 'C', (80.0, 15.0)),
    'C5':  ('auto', 'C', (165.0, 62.0)),
    'C4a': ('auto', 'C', (150.0, 35.0)),
    'C4b': ('auto', 'C', (185.0, 35.0)),
    'Rt':  ('auto', 'C', (165.0, 14.0)),
}
AUTO_STEP = 2.0               # mm: the search grid
AUTO_CLEAR = 1.0              # mm between whatever two parts take (outline groove, slots, holes, text)
BOARDS = {n: dict(B.BOARDS[n], title_at=at) for n, at in (('W', (176.0, 98.0)), ('C', (105.0, 6.5)))}   # sizes: box_layout
# wires that leave a board: (board, label, u, v); the label sits under the hole. Polarity (analysis/system.py, the fit):
# woofer +1, mid and tweeter -1: the coax's two sections are wired reversed, their hot wires to the drivers' - terminals
WIRES = [
    ('W', 'IN+', 30.0, 98.0), ('W', 'IN-', 52.0, 98.0), ('W', 'WOOF+', 86.0, 98.0), ('W', 'WOOF-', 114.0, 98.0),
    ('W', 'RZ', 136.0, 98.0), ('W', 'RZ', 152.0, 98.0),
    ('C', 'IN+', 26.0, 136.0), ('C', 'IN-', 44.0, 136.0), ('C', 'T', 66.0, 136.0), ('C', 'T', 82.0, 136.0),
    ('C', 'W', 104.0, 136.0), ('C', 'W', 120.0, 136.0),
]
NOTES = {'C': ('W,T HOT TO -', (160.0, 136.0))}


# ------------------------------------------------------------------ text
def text_poly(s, size=TEXT_SIZE, centre=(0.0, 0.0), angle=0.0):
    """the text's outlines (shapely), centred on `centre`, turned `angle` degrees"""
    return affinity.translate(_text_at_origin(s, size, angle), *centre)


@functools.lru_cache(maxsize=None)
def _text_at_origin(s, size, angle):
    tp = TextPath((0, 0), s, size=size, prop=FONT)
    g = None
    for ring in tp.to_polygons():
        if len(ring) < 3:
            continue
        p = Polygon(ring).buffer(0)
        g = p if g is None else g.symmetric_difference(p)       # a glyph's holes: even-odd
    minx, miny, maxx, maxy = g.bounds
    g = affinity.translate(g, -(minx + maxx) / 2, -(miny + maxy) / 2)
    return affinity.rotate(g, angle, origin=(0, 0))


# ------------------------------------------------------------------ parts
def items() -> list:
    """every stocked item as a part on a board: id, network part, label, value text, kind, size"""
    out = []
    for p in BOM['parts']:
        n = len(p['items'])
        for k, it in enumerate(sorted(p['items'], key=lambda q: -q['value'])):     # a: the biggest
            pid = p['part'] + ('abcdefgh'[k] if n > 1 else '')
            unit = {'mH': 'mH', 'uF': '\u00b5F', 'ohm': '\u03a9'}[p['unit']]
            out.append(dict(id=pid, part=p['part'], family=p['family'], value=it['value'], label=it['label'],
                            text='%s %s%s' % (pid, ('%g' % it['value']), unit), size=it['size']))
    return out


def geometry(it, place):
    """footprint (shapely, board coordinates), height off the board, axis in box coordinates"""
    board, axis, (cu, cv) = place
    s = it['size']
    if 'd' in s:                                   # a cylinder: coil (d x h, axis along h) or capacitor (d x length)
        d, h = s['d'], s['h']
        if axis == 'n':
            fp, top = Point(cu, cv).buffer(d / 2, 64), h
        elif axis == 'u':
            fp, top = sbox(cu - h / 2, cv - d / 2, cu + h / 2, cv + d / 2), d
        else:
            fp, top = sbox(cu - d / 2, cv - h / 2, cu + d / 2, cv + h / 2), d
    else:                                          # a resistor l x w x h, lying with l along the axis
        l_, w_, h_ = s['l'], s['w'], s['h']
        fp = sbox(cu - l_ / 2, cv - w_ / 2, cu + l_ / 2, cv + w_ / 2) if axis == 'u' else sbox(cu - w_ / 2, cv - l_ / 2, cu + w_ / 2, cv + l_ / 2)
        top = h_
    box_axis = {'n': 'Y', 'u': 'X', 'v': 'Z'}[axis]
    return fp, top, box_axis


def ties_and_leads(it, place, fp):
    """two cable-tie slots across the part (over its top), and its two lead holes"""
    board, axis, (cu, cv) = place
    minx, miny, maxx, maxy = fp.bounds
    slots, leads = [], []
    coil = it['family'].endswith('coil')
    if axis in ('n', 'v') and not (coil and axis == 'n'):
        # along v: the tie goes round it across u
        slots = [(minx - SLOT_OUT, cv, 90.0), (maxx + SLOT_OUT, cv, 90.0)]
    if axis == 'u':
        slots = [(cu, miny - SLOT_OUT, 0.0), (cu, maxy + SLOT_OUT, 0.0)]
    if coil and axis == 'n':
        slots = [(minx - SLOT_OUT, cv, 90.0), (maxx + SLOT_OUT, cv, 90.0)]
    if coil:
        # its leads leave anywhere: two holes at its lower right, outside it
        leads = [(maxx - 4.0, miny - 3.5), (maxx - 12.0, miny - 3.5)] if axis != 'n' else \
                [(cu + (fp.bounds[2] - cu) * 0.72, cv - (fp.bounds[2] - cu) * 0.72 - 3.0), (cu + (fp.bounds[2] - cu) * 0.6, cv - (fp.bounds[2] - cu) * 0.84 - 3.0)]
    elif axis == 'u':
        leads = [(minx - 3.0, cv), (maxx + 3.0, cv)]
    else:
        leads = [(cu, miny - 3.0), (cu, maxy + 3.0)]
    return slots, leads


def slot_poly(u, v, ang):
    return affinity.rotate(sbox(u - SLOT[0] / 2, v - SLOT[1] / 2, u + SLOT[0] / 2, v + SLOT[1] / 2), ang, origin=(u, v))


def label_poly(it, place, fp):
    board, axis, (cu, cv) = place
    spec = 'in'
    if spec == 'in':
        minx, miny, maxx, maxy = fp.bounds
        w, h = maxx - minx, maxy - miny
        ang = 90.0 if h > w * 1.15 else 0.0
        inside = fp.buffer(-1.5)
        for size in SIZES:
            tp = text_poly(it['text'], size, (cu, cv), ang)
            if inside.contains(tp):
                return tp, 'name and value'
        name, val = it['text'].split(' ', 1)
        for size in SIZES:                         # the value under the name, on two lines
            off = size * 0.62
            a = text_poly(name, size, (cu, cv + off) if ang == 0 else (cu - off, cv), ang)
            b = text_poly(val, size, (cu, cv - off) if ang == 0 else (cu + off, cv), ang)
            tp = unary_union([a, b])
            if inside.contains(tp):
                return tp, 'name and value, two lines'
        for size in SIZES:                         # small parts: the value only (the name is in the parts list)
            tp = text_poly(val, size, (cu, cv), ang)
            if inside.contains(tp):
                return tp, 'value only'
        raise ValueError('%s: its text does not fit inside its outline' % it['id'])
    raise ValueError(spec)


def layout() -> dict:
    out = {}
    for b, info in BOARDS.items():
        w, h = info['size']
        out[b] = dict(title=info['title'], w=w, h=h, t=PLATE_T, bottom_from_bottom=info['bottom_from_bottom'],
                      feet=[(B.FOOT['inset'], B.FOOT['inset']), (w - B.FOOT['inset'], B.FOOT['inset']),
                            (B.FOOT['inset'], h - B.FOOT['inset']), (w - B.FOOT['inset'], h - B.FOOT['inset'])],
                      parts=[], wires=[], marks=[])
    for b, lab, u, v in WIRES:
        out[b]['wires'].append(dict(label=lab, u=u, v=v, text_poly=text_poly(lab, TEXT_SMALL, (u, v - 7.0))))
    for b, (s_, (u, v)) in NOTES.items():
        out[b]['marks'].append(dict(text=s_, poly=text_poly(s_, TEXT_SMALL, (u, v))))
    for b, d in out.items():
        d['marks'].append(dict(text=d['title'], poly=text_poly(d['title'], TEXT_SIZE, BOARDS[b]['title_at'])))
    taken = {b: [Point(u, v).buffer(WIRE_D / 2 + 0.5) for _, _, u, v in [w_ for w_ in WIRES if w_[0] == b]] +
             [w_['text_poly'] for w_ in d['wires']] + [m['poly'] for m in d['marks']] +
             [Point(f).buffer(FOOT_KEEP) for f in d['feet']] for b, d in out.items()}
    its = [it for it in items() if it['family'] != 'resistor_50w']      # the 50 W resistor is on the heat sink plate
    fixed = [it for it in its if PLACE[it['id']][0] != 'auto']
    auto = sorted([it for it in its if PLACE[it['id']][0] == 'auto'], key=lambda it: -part_area(it))
    for it in fixed + auto:
        spec = PLACE[it['id']]
        if spec[0] == 'auto':
            place, made = auto_place(it, spec[1], spec[2], out[spec[1]], taken[spec[1]])
        else:
            place, made = spec, make_part(it, spec)
        out[place[0]]['parts'].append(made)
        taken[place[0]].append(made['whole'])
    return out


def part_area(it):
    s = it['size']
    return s['d'] * s['h'] if 'd' in s else s['l'] * s['w']


def make_part(it, place):
    fp, top, ax = geometry(it, place)
    slots, leads = ties_and_leads(it, place, fp)
    lab, where = label_poly(it, place, fp)
    groove = fp.buffer(GROOVE_GAP + GROOVE_W, 64).difference(fp.buffer(GROOVE_GAP, 64))
    sl = [slot_poly(*q) for q in slots]
    whole = unary_union([fp.buffer(GROOVE_GAP + GROOVE_W), lab] + sl + [Point(q).buffer(LEAD_D / 2) for q in leads])
    return dict(id=it['id'], part=it['part'], family=it['family'], label=it['label'], text=it['text'], axis=place[1],
                box_axis=ax, centre=list(place[2]), height=top, footprint=fp, groove=groove, text_poly=lab, text_where=where,
                slots=sl, slot_centres=slots, leads=leads, whole=whole)


def auto_place(it, b, anchor, d, taken):
    """the free spot nearest the anchor (grid AUTO_STEP), along u or v, for the part with everything it takes"""
    board = prep(sbox(EDGE, EDGE, d['w'] - EDGE, d['h'] - EDGE))
    busy = prep(unary_union(taken).buffer(AUTO_CLEAR))
    n_u, n_v = int(d['w'] / AUTO_STEP), int(d['h'] / AUTO_STEP)
    spots = sorted(((i * AUTO_STEP, j * AUTO_STEP) for i in range(1, n_u) for j in range(1, n_v)),
                   key=lambda q: (q[0] - anchor[0]) ** 2 + (q[1] - anchor[1]) ** 2)
    for q in spots:
        for axis in ('u', 'v'):
            place = (b, axis, q)
            try:
                m = make_part(it, place)
            except ValueError:
                continue
            if board.contains(m['whole']) and not busy.intersects(m['whole']):
                return place, m
    raise RuntimeError('%s: no room on board %s' % (it['id'], b))


# ------------------------------------------------------------------ placing on the back panel (head coordinates)
def to_box(b, u, v, z_off=0.0):
    """a board point (u, v, z off its face) in head coordinates: the board's face is z_off = 0, the MDF behind it"""
    d = BOARDS[b]
    w, h = d['size']
    x = -w / 2 + u
    z = B.ZB + d['bottom_from_bottom'] + v
    y = B.Y0 + B.D - B.T - B.BOARD_FEET_STANDOFF - PLATE_T - z_off
    return x, y, z


def coil_box(b, p):
    """a coil's body as an axis-aligned box in head coordinates: (lo, hi)"""
    minx, miny, maxx, maxy = p['footprint'].bounds
    x0, y0, z0 = to_box(b, minx, miny, 0.0)
    x1, y1, z1 = to_box(b, maxx, maxy, p['height'])
    return (min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1))


def box_gap(a, b_):
    d = [max(0.0, max(a[0][k], b_[0][k]) - min(a[1][k], b_[1][k])) for k in range(3)]
    return math.sqrt(sum(x * x for x in d))


def problems(L=None) -> list:
    L = L or layout()
    out = []
    for b, d in L.items():
        board = sbox(EDGE, EDGE, d['w'] - EDGE, d['h'] - EDGE)
        feet = [Point(f).buffer(FOOT_KEEP) for f in d['feet']]
        taken = []
        for p in d['parts']:
            whole = unary_union([p['footprint'].buffer(GROOVE_GAP + GROOVE_W), p['text_poly']] + p['slots'] +
                                [Point(q).buffer(LEAD_D / 2) for q in p['leads']])
            if not board.contains(whole):
                out.append('%s: off board %s' % (p['id'], b))
            for f in feet:
                if whole.intersects(f):
                    out.append('%s: over a foot (board %s)' % (p['id'], b))
            for pid, g in taken:
                if whole.intersects(g):
                    out.append('%s and %s overlap (board %s)' % (p['id'], pid, b))
            taken.append((p['id'], whole))
        for wv in d['wires']:
            g = unary_union([Point(wv['u'], wv['v']).buffer(WIRE_D / 2 + 0.5), wv['text_poly']])
            if not board.contains(g):
                out.append('wire %s off board %s' % (wv['label'], b))
            for pid, t in taken:
                if g.intersects(t):
                    out.append('wire %s over %s (board %s)' % (wv['label'], pid, b))
            for f in feet:
                if g.intersects(f):
                    out.append('wire %s over a foot (board %s)' % (wv['label'], b))
            taken.append(('wire ' + wv['label'], g))
        for m in d['marks']:
            if not board.contains(m['poly']):
                out.append('mark %r off board %s' % (m['text'], b))
            for pid, t in taken:
                if m['poly'].intersects(t):
                    out.append('mark %r over %s (board %s)' % (m['text'], pid, b))
            for f in feet:
                if m['poly'].intersects(f):
                    out.append('mark %r over a foot (board %s)' % (m['text'], b))
        top = max(p['height'] for p in d['parts'])
        if top > B.BOARD['parts_h']:
            out.append('board %s: a part %.0f mm tall (%.0f allowed)' % (b, top, B.BOARD['parts_h']))
    # coils: apart, or at right angles with a gap; away from the aluminium plate
    coils = [(b, p) for b, d in L.items() for p in d['parts'] if p['family'].endswith('coil')]
    hs = heat_sink_box()
    for i in range(len(coils)):
        bi, pi = coils[i]
        ci = coil_box(bi, pi)
        if box_gap(ci, hs) < ALU_GAP:
            out.append('%s: %.0f mm from the heat sink plate (%g wanted)' % (pi['id'], box_gap(ci, hs), ALU_GAP))
        for j in range(i + 1, len(coils)):
            bj, pj = coils[j]
            cj = coil_box(bj, pj)
            mi = [(ci[0][k] + ci[1][k]) / 2 for k in range(3)]
            mj = [(cj[0][k] + cj[1][k]) / 2 for k in range(3)]
            dist = math.dist(mi, mj)
            if dist < COIL_FAR and (pi['box_axis'] == pj['box_axis'] or box_gap(ci, cj) < COIL_GAP):
                out.append('coils %s and %s: %.0f mm apart, axes %s/%s, gap %.0f' % (pi['id'], pj['id'], dist, pi['box_axis'],
                                                                                    pj['box_axis'], box_gap(ci, cj)))
    # the boards in the top section: above the upper brace, under the top, clear of the inner cable guide
    (_, u1, _), _ = B.braces()
    for b, d in L.items():
        z0 = B.ZB + d['bottom_from_bottom']
        z1 = z0 + d['h']
        if z0 - u1 < 5.0:
            out.append('board %s: %.1f mm above the upper brace (5 wanted)' % (b, z0 - u1))
        if (B.ZT - B.T) - z1 < 12.0:
            out.append('board %s: %.1f mm under the top (12 wanted: the inner cable guide)' % (b, (B.ZT - B.T) - z1))
        if d['w'] > B.IW - 10:
            out.append('board %s too wide' % b)
        # with its parts on, it passes the woofer's cut-out, fed in along its width
        sect = math.hypot(d['h'], PLATE_T + RIM_H + max(p['height'] for p in d['parts']))
        if sect > B.WOOFER_CUTOUT_D - 5:
            out.append('board %s: %.0f mm across with its parts, the woofer\'s cut-out is %.0f' % (b, sect, B.WOOFER_CUTOUT_D))
    zs = sorted((B.ZB + d['bottom_from_bottom'], B.ZB + d['bottom_from_bottom'] + d['h']) for d in L.values())
    if zs[1][0] - zs[0][1] < 8.0:
        out.append('the boards %.1f mm apart (8 wanted)' % (zs[1][0] - zs[0][1]))
    return out


def heat_sink_box():
    """the aluminium plate on the right side panel's inner face: (lo, hi), head coordinates"""
    H = B.HEATSINK
    x1 = B.IW / 2 - H['standoff']
    yc, zc = B.Y0 + H['from_front'], B.ZT - H['centre_below_top']
    return (x1 - H['t'], yc - H['w'] / 2, zc - H['h'] / 2), (x1, yc + H['w'] / 2, zc + H['h'] / 2)


# ------------------------------------------------------------------ output
def polys_json(g):
    """shapely (multi)polygon -> [[outer, hole, ...], ...] with points rounded to 0.01 mm"""
    gs = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    r = lambda ring: [[round(x, 2), round(y, 2)] for x, y in list(ring.coords)[:-1]]
    return [[r(p.exterior)] + [r(i) for i in p.interiors] for p in gs if not p.is_empty]


def to_json(L) -> dict:
    out = dict(note='The two crossover boards (board_layout.py). Board coordinates: u from the left edge seen from the front of '
                    'the box, v from the bottom edge, mm; the face (towards the baffle) is printed on the bed.',
               plate_t=PLATE_T, rim=dict(w=RIM_W, h=RIM_H), mark_depth=MARK_DEPTH, lead_d=LEAD_D, wire_d=WIRE_D,
               foot=dict(B.FOOT, standoff=B.BOARD_FEET_STANDOFF), grommet=B.GROMMET, boards={})
    for b, d in L.items():
        out['boards'][b] = dict(
            title=d['title'], w=d['w'], h=d['h'], bottom_from_bottom=d['bottom_from_bottom'], feet=d['feet'],
            parts=[dict(id=p['id'], part=p['part'], label=p['label'], text=p['text'], axis=p['axis'], centre=p['centre'],
                        height=p['height'], footprint=polys_json(p['footprint']), groove=polys_json(p['groove']),
                        text_poly=polys_json(p['text_poly']), slots=[polys_json(s) for s in p['slots']],
                        leads=[[round(a, 2), round(c, 2)] for a, c in p['leads']]) for p in d['parts']],
            wires=[dict(label=w_['label'], u=w_['u'], v=w_['v'], text_poly=polys_json(w_['text_poly'])) for w_ in d['wires']],
            marks=[dict(text=m['text'], poly=polys_json(m['poly'])) for m in d['marks']])
    return out


def draw(L, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly, Rectangle, Circle
    fig, axs = plt.subplots(2, 1, figsize=(11.7, 16.5), gridspec_kw=dict(height_ratios=[L['C']['h'], L['W']['h']]))
    for ax, b in zip(axs, ('C', 'W')):
        d = L[b]
        ax.set_aspect('equal')
        ax.set_xlim(-12, d['w'] + 12)
        ax.set_ylim(-14, d['h'] + 8)
        ax.axis('off')
        ax.add_patch(Rectangle((0, 0), d['w'], d['h'], facecolor='#eef2f6', edgecolor='#1a1a1a', lw=1.2))
        ax.add_patch(Rectangle((RIM_W, RIM_W), d['w'] - 2 * RIM_W, d['h'] - 2 * RIM_W, facecolor='none', edgecolor='#9aa7b4',
                               lw=0.6, ls='--'))

        def fill(g, fc, ec='none', lw=0.0, z=2):
            for poly in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
                ax.add_patch(MPoly(list(poly.exterior.coords), closed=True, facecolor=fc, edgecolor=ec, lw=lw, zorder=z))
                for i in poly.interiors:
                    ax.add_patch(MPoly(list(i.coords), closed=True, facecolor='#eef2f6' if fc != 'none' else 'none',
                                       edgecolor=ec, lw=lw, zorder=z + 0.1))
        for p in d['parts']:
            col = '#f3d9b1' if p['family'].endswith('coil') else ('#cfe3f7' if p['family'] in ('bipolar', 'film') else '#e5d4f0')
            fill(p['footprint'], col, z=1)
            fill(p['groove'], '#1a1a1a', z=2)
            fill(p['text_poly'], '#1a1a1a', z=3)
            for s in p['slots']:
                fill(s, '#c0392b', z=3)
            for q in p['leads']:
                ax.add_patch(Circle(q, LEAD_D / 2, facecolor='white', edgecolor='#1f5fa8', lw=0.8, zorder=3))
            if p['family'].endswith('coil'):
                arrow = {'n': 'axis: out of the board', 'u': 'axis: across', 'v': 'axis: up'}[p['axis']]
                minx, miny, maxx, maxy = p['footprint'].bounds
                ax.text(p['centre'][0], miny - 1.5 if p['axis'] != 'n' else maxy + 1.0, arrow, ha='center',
                        va='top' if p['axis'] != 'n' else 'bottom', fontsize=6.5, color='#8a5a00', zorder=4)
        for w_ in d['wires']:
            ax.add_patch(Circle((w_['u'], w_['v']), WIRE_D / 2, facecolor='white', edgecolor='#1a1a1a', lw=0.9, zorder=3))
            fill(w_['text_poly'], '#1a1a1a', z=3)
        for m in d['marks']:
            fill(m['poly'], '#1a1a1a', z=3)
        for f in d['feet']:
            ax.add_patch(Circle(f, B.FOOT['tube_od'] / 2, facecolor='none', edgecolor='#2e7d32', lw=1.0, ls='--', zorder=3))
            ax.add_patch(Circle(f, 4.0, facecolor='white', edgecolor='#2e7d32', lw=1.0, zorder=3))
        ax.set_title('Board %s (%s): %g x %g mm, its bottom edge %g mm above the box\'s bottom face. Seen from the front '
                     '(the face with the markings). Red: cable-tie slots; blue: lead holes; green: feet.' %
                     (b, d['title'].lower(), d['w'], d['h'], d['bottom_from_bottom']), fontsize=9, loc='left')
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    L = layout()
    pr = problems(L)
    with open(os.path.join(HERE, 'board_layout.json'), 'w', encoding='utf-8') as fh:
        json.dump(dict(to_json(L), problems=pr), fh, indent=0)
    os.makedirs(os.path.join(HERE, 'drawings'), exist_ok=True)
    draw(L, os.path.join(HERE, 'drawings', 'B09_boards.png'))
    return L, pr


if __name__ == '__main__':
    _, pr = main()
    print('problems:', pr if pr else 'none')
