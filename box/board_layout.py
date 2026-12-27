"""board_layout.py - the printed crossover board: where each stocked part sits, its outline and its value recessed into
the board, the cable-tie slots, the wire holes, the feet; and the checks (parts apart, coils apart or at right angles
and clear of Rw's heat sink, feet reachable, the board where box_layout.py puts it). Pure Python: build_board.py (Blender)
makes the solid from box/board_layout.json, which this writes, with box/drawings/B09_boards.png.

Owner (2026-12-23): "design a 3d printed crossover board with embossed component spec and shape indication and with feet
connected to the enclosure board with antivibration screw-through pads" (M3 x 6.6 grommets); "not raised on the surface
but embossed under the surface". The parts: analysis/parts_bom.json (stocked values, sizes from the shops' pages).

One board since 2026-12-26 (docs/superpowers/specs/2026-12-26-crossover-on-the-floor-design.md, 5.2; until then two, the
woofer's W and the coax's C, on the back panel above the upper brace): board X, face up on the floor of the bottom
compartment, solder side down, on six feet (four on the corner blocks, two on the floor), put in through the hatch in
the right side. Coils (spec 5.2: placed by hand, turned before anything else; the outline, Rw's heat sink and the coupling
rule are hard limits): any two closer than 100 mm (centres) have their axes at right angles and 15 mm between their
bodies (Gravesen, coils.htm: no change at 10 cm; stacked coils +15 % / -10 %); 50 mm from the aluminium heat sink that Rw,
the 50 W resistor, sits on (same source: a cored coil beside aluminium lost 14.5 %), in 3D: the plate stands on the
baffle in front of the board's front edge. The iron coils next to feet; the input and the drivers' holes at the back
edge (the posts, and the wires that come down at x 0), Rw's pair at the front edge.
The board prints face down (markings on the bed: crisp, no supports); feet and rim rise from the back.
Text: DejaVu Sans Bold (shipped with matplotlib; Bitstream Vera licence, which allows its use in made things), drawn
by matplotlib's TextPath and turned into outlines with shapely.

Coordinates on the board: u from its left edge (x0 in box coordinates, the left seen from the front) across, v from its
front edge (y0, towards the baffle) towards the back, z up off its face (to_box).

Prior art checked: printed crossover plates on Printables / MakerWorld (zip-tie posts, 3 mm screws) and diyAudio threads
(zip ties, PETG near heat), from the parts research; the Hershey stroke fonts (would need a download); KiCad (a printed
plate is not a PCB; its footprint libraries do not cover loudspeaker coils). Glyphs from matplotlib + shapely are a few
lines of glue. The wiring under the boards (routes): see the prior-art note above GRID; shapely and scipy do the
geometry, the path search is Lee's maze routing with A*.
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
RIM_W, RIM_H = 3.0, 8.0       # a rim round the edge, under it: it stiffens the board between its six feet (no middle
#                               rib, which would cross holes; the two feet at mid-length keep it from sagging)
MARK_DEPTH = 0.6              # outlines and text, cut into the face
GROOVE_W, GROOVE_GAP = 1.0, 0.5   # an outline: a groove 1 mm wide, 0.5 mm outside the part
TEXT_SIZE, TEXT_SMALL = 6.0, 5.0  # font size (cap height 4.4 / 3.6 mm, strokes 1.05 / 0.87 mm)
SIZES = (6.0, 5.0, 4.0)       # tried in turn for a part's text, inside its outline (size 4: strokes 0.7 mm)
LEAD_D = 2.5                  # lead holes
SLOT = (4.5, 2.0)             # cable-tie slots: ties up to 3.6 mm wide
SLOT_OUT = 3.0                # a slot's centre this far outside the part
WIRE_D = 4.5                  # holes for the wires that leave the board: the coax cords pass the cable guide at up to 4.18 mm
LABEL_OFF = 7.0               # a wire hole's label, this far from it towards the board's middle
COIL_FAR, COIL_GAP, ALU_GAP = 100.0, 15.0, 50.0
FOOT_KEEP = 8.0               # no part within this of a foot's axis: the screwdriver goes straight down to it
EDGE = 3.0                    # parts this far inside the board's edge

# where each part sits. Coils by hand (their spacing and axes matter): board, axis ('n' normal to the board: a flat
# coil, its axis up; 'u' across; 'v' front to back), centre (u, v). The other parts: ('auto', board, anchor (u, v)):
# placed largest first at the free spot nearest the anchor, along u or v, its outline, slots, lead holes and text clear
# of everything placed.
# The coils (2026-12-26, spec 5.2; Lz gone 2026-12-27 with the compensation network): the woofer's iron one, L1, flat at
# the back left, 48 from the foot there; the coax's air ones down the right, L2 flat at the front
# (66 from Rw's heat sink, the nearest coil to it), L3 across, L4 front to back: the two pairs closer than COIL_FAR (L2-L3
# 75, L3-L4 60) have their axes at right angles and 36 and 38 mm between their bodies. The tallest, L1, 46.
PLACE = {
    'L1':  ('X', 'n', (36.0, 200.0)),
    'L2':  ('X', 'n', (165.0, 65.0)),
    'L3':  ('X', 'u', (170.0, 140.0)),
    'L4':  ('X', 'v', (165.0, 200.0)),
    'C1':  ('auto', 'X', (80.0, 150.0)),
    'C2':  ('auto', 'X', (130.0, 100.0)),
    'C3':  ('auto', 'X', (135.0, 160.0)),
    'C4':  ('auto', 'X', (140.0, 190.0)),
    'C5':  ('auto', 'X', (130.0, 215.0)),
    'Rm':  ('auto', 'X', (105.0, 205.0)),
    'Rt':  ('auto', 'X', (105.0, 185.0)),
}
AUTO_STEP = 2.0               # mm: the search grid
AUTO_CLEAR = 1.0              # mm between whatever two parts take (outline groove, slots, holes, text)
BOARDS = {'X': dict(B.XBOARD, title_at=(52.0, 8.0))}                  # size and place: box_layout
# The circuit (owner 2026-12-25: "how things should be connected ... and with which polarity in each part"): each solder
# joint under the board and what meets there, a part's id (one of its two leads) or a wire hole's label. It is
# analysis/system.py's networks_a, its three ladders on one board (tests/test_board.py checks it against that): their
# input nodes are one joint, 'in', and their grounds one, 'gnd'; parts_bom.json's polarity (1, -1, -1): the coax's hot
# sides (M3, T3) go to its - terminals, through the holes W- and T-.
JOINTS = {
    'X': [('in', ('IN+', 'L1', 'Rm', 'Rt')),
          ('W1', ('L1', 'RW')), ('W2', ('RW', 'C1', 'WOOF+')),
          ('M1', ('Rm', 'C2')), ('M2', ('C2', 'L2', 'L3')), ('M3', ('L3', 'C3', 'W-')),
          ('T1', ('Rt', 'C4')), ('T2', ('C4', 'L4', 'C5')), ('T3', ('C5', 'T-')),
          ('gnd', ('C1', 'WOOF-', 'IN-', 'L2', 'C3', 'L4', 'W+', 'T+'))],
}
RESISTOR_RAISE = 6.0          # mm: the 20 W resistors stand off the board on their leads (air under them), no tie
UNDER_MAX = math.floor(B.BOARD_FEET_STANDOFF - 6.0)   # mm: nothing under the board deeper than this (6 mm clear of the
#                                                       corner blocks' tops under its ends)
# The joints' colours on the sheets and in the renders: red and black for the amplifier's + and - sides (the wiring
# convention), the others the default categorical palette's slots 1-7 in fixed order (the dataviz skill's palette.md; its
# slot 8 is red). One board has eight such joints: the eighth takes again the slot whose joints lie furthest
# from theirs (joint_colours); every joint's name is printed beside its runs (label_at; label_lead, where a leader runs
# from it), so none is told by colour alone
PLUS_COL, GND_COL = '#d62728', '#1a1a1a'
NODE_COLS = ('#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2')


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


# ------------------------------------------------------------------ the wire holes
# wires that leave the board: (board, label, u, v); the label sits beside the hole, towards the board's middle. Polarity
# (analysis/system.py, the fit): woofer +1, mid and tweeter -1: the coax's two sections are wired reversed, their hot
# wires to the drivers' - terminals. The coax's cord holes are labelled by the coax terminal each wire lands on
# (2026-12-25, for the wiring sheets): W the cone (the head's cord pipe is marked W too), T the tweeter; the note beside
# them says the reversal is meant.
# Where (spec 5.2): the input and the drivers' holes in a strip along the back edge, the six drivers' holes centred on the
# middle (their wires come down the back wall at x 0) and the input's within 40 of it (the posts are at x -12.5, red +,
# and +12.5); Rw's pair along the front edge, under its plate. The pairs' order along the back edge (each pair side by
# side: one cord or two wires that run together), and which hole of a pair: of the 192 arrangements (the four pairs in
# any order but with IN's in one of the two inner places, which keeps it within 40 of the middle; either hole of each
# pair first), each laid out (back_holes, layout) and routed in full (routes), of those whose runs break no rule and cross
# least the shortest that keeps the coax's two pairs side by side, over their note (scratch study of 2026-12-27, for the
# 12-part circuit: 112 break no rule, 20 break one, 32 do not lay out, 28 do not route; of the clean ones five cross twice,
# none less; this one 1947 mm of runs, the shortest of the five 1859 with IN between T and W). IN+ comes left of IN-, as the
# red post is left of the black one: the post pair does not cross.
BACK_ORDER = ('WOOF+', 'WOOF-', 'IN+', 'IN-', 'T+', 'T-', 'W+', 'W-')
BACK_V, FRONT_V = B.XBOARD['size'][1] - 8.0, 8.0      # the strips' holes: 8 in from the back edge and from the front edge
HOLE_PITCH, LABEL_GAP = 18.0, 3.0   # neighbouring holes in a strip this far apart, or further where their labels need it


def back_holes(order) -> list:
    """the back strip's holes [(label, u)], left to right in `order`: each two neighbours HOLE_PITCH apart, or as far as
    their labels need for LABEL_GAP between them (rounded up to 0.5 mm); the six drivers' holes centred on the middle"""
    wide = [_text_at_origin(lab, TEXT_SMALL, 0.0).bounds for lab in order]
    wide = [x1 - x0 for x0, _, x1, _ in wide]
    us = [0.0]
    for a, c in zip(wide, wide[1:]):
        us.append(us[-1] + max(HOLE_PITCH, math.ceil(((a + c) / 2 + LABEL_GAP) * 2) / 2))
    drv = [u for lab, u in zip(order, us) if not lab.startswith('IN')]
    shift = B.XBOARD['size'][0] / 2 - (min(drv) + max(drv)) / 2
    return [(lab, u + shift) for lab, u in zip(order, us)]


def wires_and_notes(order):
    """WIRES and NOTES for a back strip order: the back strip; Rw's pair on the middle of the front strip; the note under
    the W and T holes' labels, centred on them"""
    back = back_holes(order)
    mid = B.XBOARD['size'][0] / 2
    wires = [('X', lab, u, BACK_V) for lab, u in back] + [('X', 'RW', mid - 11.0, FRONT_V), ('X', 'RW', mid + 11.0, FRONT_V)]
    wt = [u for lab, u in back if lab in ('W+', 'W-', 'T+', 'T-')]
    return wires, {'X': ('REVERSED ON PURPOSE', ((min(wt) + max(wt)) / 2, BACK_V - 2 * LABEL_OFF), 4.0)}   # text, centre, size


WIRES, NOTES = wires_and_notes(BACK_ORDER)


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
        top = h_ + RESISTOR_RAISE                  # it stands on its leads
    box_axis = {'n': 'Z', 'u': 'X', 'v': 'Y'}[axis]          # the board lies face up (to_box)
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
    if it['family'].startswith('resistor'):
        # stands RESISTOR_RAISE off the board on its own leads, a dab of silicone at each end: a tie would pull it down
        # onto the PETG, which softens near 80 C (2026-12-25)
        slots = []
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
    """the board: its size, its feet (u, v) in box_layout's order with what each stands on (feet_on: 'block' or 'floor'),
    its wire holes with their labels, its marks and its parts"""
    out = {}
    bb = B.board_box()
    for b, info in BOARDS.items():
        w, h = info['size']
        feet = B.board_feet()
        out[b] = dict(title=info['title'], w=w, h=h, t=PLATE_T,
                      feet=[(round(x - bb['x0'], 6), round(y - bb['y0'], 6)) for x, y, _ in feet],
                      feet_on=[on for _, _, on in feet], parts=[], wires=[], marks=[])
    for b, lab, u, v in WIRES:
        off = -LABEL_OFF if v > out[b]['h'] / 2 else LABEL_OFF
        out[b]['wires'].append(dict(label=lab, u=u, v=v, text_poly=text_poly(lab, TEXT_SMALL, (u, v + off))))
    for b, (s_, (u, v), size) in NOTES.items():
        out[b]['marks'].append(dict(text=s_, poly=text_poly(s_, size, (u, v))))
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


# ------------------------------------------------------------------ placing on the floor (head coordinates)
def to_box(b, u, v, z_off=0.0):
    """a board point (u, v, z_off up off its face) in head coordinates: the board lies face up where box_layout.board_box()
    puts it, u along +X from its left edge, v along +Y from its front edge"""
    bb = B.board_box()
    return bb['x0'] + u, bb['y0'] + v, bb['z_face'] + z_off


def post_wire_m() -> float:
    """m of wire for the one pair from the binding posts to the IN+ and IN- holes (spec 5.2, "about 0.2 m"): from each
    post's stud's inner end (red + at x -12.5, on the left seen from the front) straight to its hole, the longer of the
    two + 0.1 m of slack, rounded up to 0.05 m"""
    posts = sorted((h for h in B.holes() if h.what == 'binding post'), key=lambda h: h.x)
    holes = {lab: to_box(b, u, v) for b, lab, u, v in WIRES if lab in ('IN+', 'IN-')}
    far = max(math.dist((h.x, h.y - B.POST_STUD, h.z), holes[lab]) for h, lab in zip(posts, ('IN+', 'IN-')))
    return round(math.ceil(round((far / 1000.0 + 0.1) / 0.05, 9)) * 0.05, 2)


POST_WIRE_M = post_wire_m()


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
    # coils: apart, or at right angles with a gap; away from the heat sink (on the baffle, in front of the board)
    coils = [(b, p) for b, d in L.items() for p in d['parts'] if p['family'].endswith('coil')]
    hs = B.heat_sink_box()
    for i in range(len(coils)):
        bi, pi = coils[i]
        ci = coil_box(bi, pi)
        if box_gap(ci, hs) < ALU_GAP:
            out.append('%s: %.0f mm from the heat sink (%g wanted)' % (pi['id'], box_gap(ci, hs), ALU_GAP))
        for j in range(i + 1, len(coils)):
            bj, pj = coils[j]
            cj = coil_box(bj, pj)
            mi = [(ci[0][k] + ci[1][k]) / 2 for k in range(3)]
            mj = [(cj[0][k] + cj[1][k]) / 2 for k in range(3)]
            dist = math.dist(mi, mj)
            if dist < COIL_FAR and (pi['box_axis'] == pj['box_axis'] or box_gap(ci, cj) < COIL_GAP):
                out.append('coils %s and %s: %.0f mm apart, axes %s/%s, gap %.0f' % (pi['id'], pj['id'], dist, pi['box_axis'],
                                                                                    pj['box_axis'], box_gap(ci, cj)))
    # where the board sits in the box (clear of the sides, Rw and the posts, room under the lower brace): box_layout.problems()
    return out


# ------------------------------------------------------------------ the wiring under the boards
# Each joint's leads and wires are joined under the board by runs: bent leads, sleeved in heat-shrink, and bridges of
# insulated solid wire. Every run is insulated; only the solder points are bare. Even so the runs keep apart, the
# amplifier's + and - furthest (the review of 2026-12-25 found them 2 mm apart for 46 mm on board C).
# Prior art checked (2026-12-25): shapely (distances, crossings: used), scipy.sparse.csgraph.minimum_spanning_tree (the
# trees: used), scipy.ndimage.distance_transform_edt / _cdt (the clearance field and the A* estimate: used); for the path
# search networkx astar_path, scikit-image's MCP / route_through_array and python-pathfinding (none takes a cost per bend,
# which keeps the runs straight enough to bend by hand; networkx would need a 120 000-node state graph per run, rebuilt
# as the costs change) and FreeRouting (a PCB autorouter: needs a Specctra DSN board and Java, for a dozen hand-made runs
# whose geometry has to come back into this file for the drawings, renders and tests). So the search itself is Lee's
# maze routing (1961) with A* (Hart, Nilsson and Raphael 1968), a cost per bend and Lee's multi-pin rule (each new pin
# routed to the nearest cell of its net so far), written here in about 120 lines.
GRID = 1.0                    # mm
R_KEEP = 3.0                  # mm beyond another joint's hole's edge: no run there (the solder fillet, a slip of the iron)
RUN_GAP = 5.0                 # mm, centre to centre, wanted between runs of different joints (closer costs more)
RUN_GAP_MIN = 4.0             # mm: never closer, but where one run crosses another straight over
PG_GAP = 8.0                  # mm between the amplifier's + run and its - run, which never cross
CROSS_KEEP = 7.0              # mm: no crossing nearer any hole than this
END_FREE = 1.0                # mm at each end of a run (from its hole to the grid) that the checks leave out
TURN, NEAR, CROSS, BAND, TAP = 4.0, 3.0, 40.0, 15.0, 6.0   # costs, in mm of run: a bend, a mm closer than RUN_GAP,
# a crossing, passing under a cable tie's band, ending on a run instead of at a hole
ROUTE_TRIES = 3               # the best lead and hole assignments (by straight runs) that are routed in full


def joint_kind(members) -> str:
    """'plus' for the joint the amplifier's + reaches, 'gnd' for its -, 'node' for the rest"""
    return 'plus' if 'IN+' in members else ('gnd' if 'IN-' in members else 'node')


def _mst(pts):
    """a minimum spanning tree of the points: [(i, j), ...] (scipy)"""
    from scipy.sparse.csgraph import minimum_spanning_tree
    from scipy.spatial.distance import cdist
    if len(pts) < 2:
        return []
    m = minimum_spanning_tree(cdist(pts, pts)).tocoo()
    return sorted((int(i), int(j)) for i, j in zip(m.row, m.col))


def _assignments(d, b, n=ROUTE_TRIES):
    """of every way to give each part's two leads to its two joints and each of two same-label holes to its joints, the
    n best with their straight-run trees: (fewest conflicts, i.e. straight runs of different joints that cross, run over
    another joint's hole or through a foot; then the shortest). A joint's points depend only on its own parts' leads and
    holes, so each joint's tree, its runs through feet and its length are found once per choice of its points, and each
    two joints' crossings and runs over the other's holes once per pair of choices; the board's count is their sum (the
    same count as over all its runs at once: 11 parts on one board are 2 048 assignments)"""
    import itertools
    import numpy as np
    import shapely
    leads = {p['id']: p['leads'] for p in d['parts']}
    holes = {}
    for wv in d['wires']:
        holes.setdefault(wv['label'], []).append((wv['u'], wv['v']))
    parts = sorted(leads)
    groups = sorted(k for k, v in holes.items() if len(v) > 1)
    feet = shapely.points(np.array(d['feet'], dtype=float))
    seen, slots = {}, []                           # per joint: (member, which of its leads or holes: 0 first, 1 second)
    for _, members in JOINTS[b]:
        js = []
        for m in members:
            js.append((m, seen.get(m, 0)))
            seen[m] = seen.get(m, 0) + 1
        slots.append(js)
    one, two = {}, {}

    def single(k, pts):                            # a joint's tree: its segments, lines, points, runs through feet, length
        key = (k, pts)
        if key not in one:
            edges = _mst(list(pts))
            segs = [(pts[i], pts[j]) for i, j in edges]
            lines = shapely.linestrings(np.array(segs, dtype=float)) if segs else np.array([], dtype=object)
            conf = int((shapely.distance(lines[:, None], feet[None, :]) < B.FOOT['tube_od'] / 2 + 1.0).sum()) if segs else 0
            one[key] = (segs, lines, shapely.points(np.array(pts, dtype=float)), conf, float(shapely.length(lines).sum()))
        return one[key]

    def pair(ka, pa, kc, pc):                      # two joints: crossings and runs of one over the other's holes
        key = (ka, pa, kc, pc)
        if key not in two:
            _, la, ga, _, _ = single(ka, pa)
            _, lc, gc, _, _ = single(kc, pc)
            near = lambda lines, pts: int((shapely.distance(lines[:, None], pts[None, :]) < LEAD_D / 2 + 1.0).sum()) \
                if len(lines) else 0
            cr = int(shapely.crosses(la[:, None], lc[None, :]).sum()) if len(la) and len(lc) else 0
            two[key] = near(la, gc) + near(lc, ga) + cr
        return two[key]

    scored = []
    for bits in itertools.product((0, 1), repeat=len(parts)):
        flip = dict(zip(parts, bits))
        for perms in itertools.product(*[itertools.permutations(range(len(holes[g]))) for g in groups]):
            perm = dict(zip(groups, perms))
            pts = [tuple(tuple(leads[m][flip[m] if k == 0 else 1 - flip[m]]) if m in leads else
                         tuple(holes[m][perm[m][k] if m in perm else k]) for m, k in js) for js in slots]
            conf, length = 0, 0.0
            for a in range(len(pts)):
                s = single(a, pts[a])
                conf, length = conf + s[3], length + s[4]
                for c in range(a + 1, len(pts)):
                    conf += pair(a, pts[a], c, pts[c])
            scored.append(((conf, length), pts))
    scored.sort(key=lambda t: t[0])
    out = []
    for score, pts in scored[:n]:
        joints = []
        for k, ((name, members), js) in enumerate(zip(JOINTS[b], slots)):
            what = [m if m in leads else '%s hole' % m for m, _ in js]
            joints.append(dict(name=name, kind=joint_kind(members), members=list(members),
                               points=list(zip(what, pts[k])), segments=single(k, pts[k])[0]))
        out.append((score, joints))
    return out


def routes(L=None) -> dict:
    """per board: each joint's points (the lead and wire holes that meet there) and its runs under the board, as a builder
    makes them. The best ROUTE_TRIES lead and hole assignments are routed in full (_maze) and the one with no problem,
    the fewest crossings and the shortest runs kept. Board coordinates (u, v), as seen from the face; the runs are under
    the board. Each joint: points [(what, (u, v))], runs [[(u, v), ...]] (each from a point to a point of its joint or to
    a tap, a solder point on one of its runs), taps [(u, v)]; per board crossings [(over, under, (u, v))], run_length."""
    import copy
    L = L or layout()
    out = {}
    for b, d in L.items():
        best = None
        for _, joints in _assignments(d, b):
            joints = copy.deepcopy(joints)
            try:
                crossings = _maze(d, joints)
            except RuntimeError:
                continue
            r = dict(joints=joints, crossings=crossings, run_length=sum(_poly_len(x) for j in joints for x in j['runs']))
            key = (len(_board_problems(b, d, r)), len(crossings), r['run_length'])
            if best is None or key < best[0]:
                best = (key, r)
        if best is None:
            raise RuntimeError('board %s: no assignment routes' % b)
        out[b] = best[1]
    return out


def _poly_len(r):
    return sum(math.dist(r[i], r[i + 1]) for i in range(len(r) - 1))


def _maze(d, joints) -> list:
    """routes each joint's points into one tree (adds 'runs' and 'taps'); returns the crossings [(over, under, (u, v))].
    Lee's multi-pin rule: the pending point nearest its joint's tree so far is routed next, to any cell of that tree, by
    A* on a 1 mm grid with a cost per bend. Never: through a foot's tube or a tie slot, within R_KEEP of another joint's
    hole, within RUN_GAP_MIN of another joint's run but straight across it (a crossing, not within CROSS_KEEP of a hole),
    within PG_GAP of the amplifier's other pole. Cost: per mm, per bend, per mm closer than RUN_GAP to another joint's
    run, per crossing, per tie band passed under, per run ending on a run (a tap) rather than at a hole."""
    import heapq
    import numpy as np
    from scipy import ndimage
    import shapely
    from shapely.geometry import LineString
    w, h = d['w'], d['h']
    lo = RIM_W + 1.5
    nu, nv = int((w - 2 * lo) / GRID) + 1, int((h - 2 * lo) / GRID) + 1
    cell = lambda q: (min(nu - 1, max(0, round((q[0] - lo) / GRID))), min(nv - 1, max(0, round((q[1] - lo) / GRID))))
    pos = lambda c: (lo + c[0] * GRID, lo + c[1] * GRID)
    U, V = np.meshgrid(lo + np.arange(nu) * GRID, lo + np.arange(nv) * GRID, indexing='ij')
    disc = lambda q, r: (U - q[0]) ** 2 + (V - q[1]) ** 2 < r * r
    hard = np.zeros((nu, nv), bool)
    for f in d['feet']:
        hard |= disc(f, B.FOOT['tube_od'] / 2 + 1.0)
    band = np.zeros((nu, nv), bool)
    for p in d['parts']:
        for s in p['slots']:
            x0, y0, x1, y1 = s.buffer(1.0).bounds
            hard |= (U >= x0) & (U <= x1) & (V >= y0) & (V <= y1)
        if len(p['slots']) == 2:                       # the tie's band on the back, from slot to slot
            seg = LineString([p['slots'][0].centroid, p['slots'][1].centroid])
            band |= shapely.distance(seg, shapely.points(np.stack([U, V], axis=-1))) < 2.0
    radius = lambda what: (WIRE_D if what.endswith('hole') else LEAD_D) / 2
    holes_all = [q for j in joints for _, q in j['points']]
    nocross = np.zeros((nu, nv), bool)
    for q in holes_all:
        nocross |= disc(q, CROSS_KEEP)
    keep = {}
    for j in joints:
        m = np.zeros((nu, nv), bool)
        for what, q in j['points']:
            m |= disc(q, radius(what) + R_KEEP)
        keep[j['name']] = m
    owner = np.full((nu, nv), -1, int)                 # cell -> index of the joint whose run it carries
    for j in joints:
        j['runs'], j['taps'], j['tree'] = [], [], {cell(j['points'][0][1])}
        j['pending'] = list(range(1, len(j['points'])))
    crossings = []
    steps = ((1, 0), (-1, 0), (0, 1), (0, -1))
    while any(j['pending'] for j in joints):
        n, i = min(((n, i) for n, j in enumerate(joints) for i in j['pending']),
                   key=lambda t: min(abs(cell(joints[t[0]]['points'][t[1]][1])[0] - c[0]) +
                                     abs(cell(joints[t[0]]['points'][t[1]][1])[1] - c[1]) for c in joints[t[0]]['tree']))
        j = joints[n]
        start = cell(j['points'][i][1])
        own_pts = {cell(q) for _, q in j['points']}
        others = (owner >= 0) & (owner != n)
        dist = ndimage.distance_transform_edt(~others) * GRID if others.any() else np.full((nu, nv), 1e9)
        bad = hard | np.logical_or.reduce([keep[k['name']] for k in joints if k is not j])
        if j['kind'] in ('plus', 'gnd'):
            opp = [m for m, k in enumerate(joints) if k['kind'] == {'plus': 'gnd', 'gnd': 'plus'}[j['kind']]]
            pole = np.isin(owner, opp)
            if pole.any():
                bad |= ndimage.distance_transform_edt(~pole) * GRID < PG_GAP
        else:
            pole = np.zeros((nu, nv), bool)
        own_zone = np.logical_or.reduce([disc(q, radius(what) + 1.5) for what, q in j['points']])
        near = (dist < RUN_GAP_MIN) & ~own_zone         # a run leaves its own hole freely (hole to grid)
        pen = NEAR * np.clip(RUN_GAP - dist, 0.0, None)
        target = np.zeros((nu, nv), bool)
        for c in j['tree']:
            target[c] = True
        hest = ndimage.distance_transform_cdt(~target, metric='taxicab') * GRID
        ok = lambda c: 0 <= c[0] < nu and 0 <= c[1] < nv
        heap = [(hest[start], 0.0, start, k) for k in range(4)]
        heapq.heapify(heap)
        cost, came, end = {(start, k): 0.0 for k in range(4)}, {}, None
        while heap:
            _, g, c, k = heapq.heappop(heap)
            if g > cost.get((c, k), 1e18):
                continue
            if target[c]:
                end = (c, k)
                break
            for k2, (du, dv) in enumerate(steps):
                c2 = (c[0] + du, c[1] + dv)
                if not ok(c2) or (bad[c2] and c2 not in own_pts):
                    continue
                path, extra = [c2], 0.0
                if near[c2] and not target[c2]:        # a crossing: straight on until clear of the other run
                    crossed = set()
                    while ok(path[-1]) and near[path[-1]] and not target[path[-1]]:
                        cc = path[-1]
                        if bad[cc] or nocross[cc] or pole[cc] or len(path) > 2 * RUN_GAP_MIN / GRID + 2:
                            break
                        if owner[cc] >= 0:
                            crossed.add(int(owner[cc]))
                        path.append((cc[0] + du, cc[1] + dv))
                    cc = path[-1]
                    if not ok(cc) or near[cc] and not target[cc] or bad[cc] and cc not in own_pts or len(crossed) != 1:
                        continue
                    extra = CROSS
                g2 = g + len(path) * GRID + (TURN if k2 != k else 0.0) + extra + float(pen[path[-1]]) \
                    + (BAND if band[path[-1]] and not band[c] else 0.0) \
                    + (TAP if target[path[-1]] and path[-1] not in own_pts else 0.0)
                st = (path[-1], k2)
                if g2 < cost.get(st, 1e18):
                    cost[st] = g2
                    came[st] = ((c, k), path)
                    heapq.heappush(heap, (g2 + hest[path[-1]], g2, path[-1], k2))
        if end is None:
            raise RuntimeError('board %s: no run for %s' % (d['title'], j['name']))
        cells, st = [end[0]], end
        while st in came:
            st, path = came[st]                        # path: the cells from the step after st to the cell reached
            cells = [st[0]] + path[:-1] + cells
        for c in cells:
            o = int(owner[c])
            if o >= 0 and o != n and (not crossings or crossings[-1][:2] != (j['name'], joints[o]['name'])
                                      or math.dist(crossings[-1][2], pos(c)) > 2 * RUN_GAP_MIN):
                crossings.append((j['name'], joints[o]['name'], pos(c)))
            if o < 0:
                owner[c] = n
            j['tree'].add(c)
        pts = [pos(c) for c in cells]
        corners = [pts[0]] + [pts[m] for m in range(1, len(pts) - 1)
                              if (pts[m][0] - pts[m - 1][0], pts[m][1] - pts[m - 1][1]) !=
                              (pts[m + 1][0] - pts[m][0], pts[m + 1][1] - pts[m][1])] + [pts[-1]]
        hit = [q for _, q in j['points'] if cell(q) == end[0]]
        if hit:
            last = tuple(hit[0])
        else:
            last = pos(end[0])
            j['taps'].append(last)
        run = [tuple(j['points'][i][1])] + corners + [last]
        j['runs'].append([q for m, q in enumerate(run) if m == 0 or math.dist(q, run[m - 1]) > 1e-9])
        j['pending'].remove(i)
    for j in joints:
        del j['tree'], j['pending']
    return crossings


def _board_problems(b, d, r) -> list:
    """one board's routed joints against the rules above (joint_problems)"""
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    out = []
    joints = r['joints']
    used = [tuple(q) for j in joints for _, q in j['points']]
    want = [tuple(q) for p in d['parts'] for q in p['leads']] + [(w_['u'], w_['v']) for w_ in d['wires']]
    if sorted(used) != sorted(want):
        out.append('board %s: the joints do not use each lead and wire hole once' % b)
    body = {}
    for j in joints:
        pts = [tuple(q) for _, q in j['points']]
        nodes = pts + [tuple(t) for t in j.get('taps', [])]
        parent = {q: q for q in nodes}
        find = lambda q: q if parent[q] == q else find(parent[q])
        lines = [LineString(x) for x in j['runs']]
        for x in j['runs']:                            # a run joins its two ends; a tap joins the run it sits on
            for e in (tuple(x[0]), tuple(x[-1])):
                if e not in parent:
                    out.append('board %s: %s has a run ending nowhere (%s)' % (b, j['name'], e))
                    parent[e] = e
            parent[find(tuple(x[0]))] = find(tuple(x[-1]))
        for t in j.get('taps', []):                    # the run that ends there, and the one it joins
            on = [x for x, g in zip(j['runs'], lines) if g.distance(Point(t)) < 1e-6]
            if len(on) < 2:
                out.append('board %s: %s has a tap on no run (%s)' % (b, j['name'], t))
            for x in on:
                parent[find(tuple(t))] = find(tuple(x[0]))
        if len({find(q) for q in pts}) != 1 or len(j['runs']) != len(pts) - 1:
            out.append('board %s: %s is not one tree of runs' % (b, j['name']))
        ends = unary_union([Point(x[0]).buffer(END_FREE) for x in j['runs']] + [Point(x[-1]).buffer(END_FREE) for x in j['runs']])
        body[j['name']] = [g.difference(ends) for g in lines]
        for g in lines:
            for f in d['feet']:
                if g.distance(Point(f)) < B.FOOT['tube_od'] / 2:
                    out.append('board %s: %s runs through the foot at %s' % (b, j['name'], f))
    for j in joints:
        for g in body[j['name']]:
            for k in joints:
                if k is j:
                    continue
                for what, q in k['points']:
                    keep = (WIRE_D if what.endswith('hole') else LEAD_D) / 2 + R_KEEP - 0.75 * GRID
                    if g.distance(Point(q)) < keep:
                        out.append('board %s: %s runs %.1f mm from %s (%s)' % (b, j['name'], g.distance(Point(q)), what, k['name']))
    pole = {'plus': 'gnd', 'gnd': 'plus'}
    for a in range(len(joints)):
        for c in range(a + 1, len(joints)):
            ja, jc = joints[a], joints[c]
            xs = [q for x, y, q in r['crossings'] if {x, y} == {ja['name'], jc['name']}]
            if xs and pole.get(ja['kind']) == jc['kind']:
                out.append('board %s: the amplifier\'s + and - runs cross' % b)
            zone = unary_union([Point(q).buffer(RUN_GAP_MIN + 1.5) for q in xs]) if xs else None
            ga = [g.difference(zone) if zone is not None else g for g in body[ja['name']]]
            gc = [g.difference(zone) if zone is not None else g for g in body[jc['name']]]
            gap = min((x.distance(y) for x in ga for y in gc if not x.is_empty and not y.is_empty), default=1e9)
            need = PG_GAP if pole.get(ja['kind']) == jc['kind'] else RUN_GAP_MIN
            if gap < need - 0.75 * GRID:
                out.append('board %s: %s and %s run %.1f mm apart' % (b, ja['name'], jc['name'], gap))
    for x, y, q in r['crossings']:
        near = min(math.dist(q, h_) for j in joints for _, h_ in j['points'])
        if near < CROSS_KEEP - 0.75 * GRID:
            out.append('board %s: %s crosses %s %.1f mm from a hole' % (b, x, y, near))
    return out


NAME_OFF = ((0.0, 10.0), (0.0, -10.0), (12.0, 0.0), (-12.0, 0.0))    # a joint of short runs: its name this far off


NAME_CLEAR = 6.0                 # a joint's name off its own solder points, mm


def label_spots(d, r) -> dict:
    """where each joint's name goes on the solder side (the sheets and the renders), {name: (spot, lead)}: on a straight
    stretch of 9 mm or more of its runs and NAME_CLEAR from its own solder points, as far as can be from every solder point, tap, crossing, wire hole's tag and name
    placed before it, lead None. A joint of short runs only (T1, two leads 11 mm apart) would have its name on its own
    points: there it goes NAME_OFF from the middle of its first run, the offset furthest from all those, and lead is
    that middle, where the consumers draw its leader to"""
    joints = r['joints']
    busy = [tuple(q) for j in joints for _, q in j['points']] + [tuple(q) for _, _, q in r['crossings']]
    busy += [tuple(t) for j in joints for t in j['taps']]
    busy += [(w_['u'], w_['v'] + (-5.0 if w_['v'] > d['h'] / 2 else 5.0)) for w_ in d['wires']]   # tags towards the middle
    out = {}
    for j in joints:
        best = None
        for run in j['runs']:
            for a, c in zip(run[:-1], run[1:]):
                if math.dist(a, c) < 9.0:
                    continue
                for f in (0.25, 0.5, 0.75):
                    q = (a[0] + f * (c[0] - a[0]), a[1] + f * (c[1] - a[1]))
                    if min(math.dist(q, z) for _, z in j['points']) < NAME_CLEAR:
                        continue
                    score = min(math.dist(q, z) for z in busy)
                    if best is None or score > best[0]:
                        best = (score, q)
        lead = None
        if best is None:                           # short runs only: beside the middle of its first, with a leader
            r0 = j['runs'][0]
            lead = ((r0[0][0] + r0[-1][0]) / 2, (r0[0][1] + r0[-1][1]) / 2)
            spot = max(((lead[0] + du, lead[1] + dv) for du, dv in NAME_OFF), key=lambda q: min(math.dist(q, z) for z in busy))
            best = (None, spot)
        busy.append(best[1])
        out[j['name']] = (best[1], lead)
    return out


def joint_problems(L, R) -> list:
    """every lead and wire hole in exactly one joint; each joint's runs join all its points (one tree, taps on its own
    runs); no run through a foot's tube; none nearer another joint's hole than its edge + R_KEEP; runs of different
    joints at least RUN_GAP_MIN apart but where one crosses another, the amplifier's + and - PG_GAP apart and never
    crossing; no crossing within CROSS_KEEP of a hole (each less 0.75 of the grid's step; each run's END_FREE at its
    ends, from the hole to the grid, left out)"""
    return [p for b, d in L.items() for p in _board_problems(b, d, R[b])]


# ------------------------------------------------------------------ output
def polys_json(g):
    """shapely (multi)polygon -> [[outer, hole, ...], ...] with points rounded to 0.01 mm"""
    gs = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    r = lambda ring: [[round(x, 2), round(y, 2)] for x, y in list(ring.coords)[:-1]]
    return [[r(p.exterior)] + [r(i) for i in p.interiors] for p in gs if not p.is_empty]


def joint_colours(r) -> dict:
    """each routed joint's colour: PLUS_COL, GND_COL, or a slot of NODE_COLS in the joints' order; past the last slot, the
    slot whose joints so far lie furthest from this one (the least distance between their points, largest)"""
    cols, nodes = {}, []
    for j in r['joints']:
        if j['kind'] != 'node':
            cols[j['name']] = PLUS_COL if j['kind'] == 'plus' else GND_COL
            continue
        if len(nodes) < len(NODE_COLS):
            slot = len(nodes)
        else:
            near = lambda s_: min(math.dist(p, q) for o, so in nodes if so == s_ for _, p in o['points'] for _, q in j['points'])
            slot = max(range(len(NODE_COLS)), key=near)
        nodes.append((j, slot))
        cols[j['name']] = NODE_COLS[slot]
    return cols


def to_json(L, R=None) -> dict:
    out = dict(note='The crossover board (board_layout.py), one since 2026-12-26: face up on the floor of the bottom '
                    'compartment, solder side down. Board coordinates: u from its left edge (seen from the front of the box) '
                    'across, v from its front edge (towards the baffle) towards the back, mm; z up off its face. box: where '
                    'it sits, head coordinates (box_layout.board_box). feet in box_layout.board_feet()\'s order, feet_on what '
                    'each stands on (a corner block or the floor). The face (the parts\' side, with the markings) is printed '
                    'on the bed.',
               plate_t=PLATE_T, rim=dict(w=RIM_W, h=RIM_H), mark_depth=MARK_DEPTH, lead_d=LEAD_D, wire_d=WIRE_D,
               foot=dict(B.FOOT, standoff=B.BOARD_FEET_STANDOFF), grommet=B.GROMMET, resistor_raise=RESISTOR_RAISE,
               under_max=UNDER_MAX, post_wire_m=POST_WIRE_M, post_from_bottom=B.POST_FROM_BOTTOM, boards={})
    for b, d in L.items():
        out['boards'][b] = dict(
            title=d['title'], w=d['w'], h=d['h'], box={k: round(v, 2) for k, v in B.board_box().items()},
            feet=d['feet'], feet_on=d['feet_on'],
            parts=[dict(id=p['id'], part=p['part'], label=p['label'], text=p['text'], axis=p['axis'], centre=p['centre'],
                        height=p['height'], footprint=polys_json(p['footprint']), groove=polys_json(p['groove']),
                        text_poly=polys_json(p['text_poly']), slots=[polys_json(s) for s in p['slots']],
                        leads=[[round(a, 2), round(c, 2)] for a, c in p['leads']]) for p in d['parts']],
            wires=[dict(label=w_['label'], u=w_['u'], v=w_['v'], text_poly=polys_json(w_['text_poly'])) for w_ in d['wires']],
            marks=[dict(text=m['text'], poly=polys_json(m['poly'])) for m in d['marks']])
    if R is not None:
        rnd = lambda q: [round(q[0], 2), round(q[1], 2)]
        for b, r in R.items():
            cols = joint_colours(r)
            spots = label_spots(L[b], r)
            out['boards'][b]['joints'] = [dict(name=j['name'], kind=j['kind'], colour=cols[j['name']], members=j['members'],
                                               label_at=rnd(spots[j['name']][0]),
                                               label_lead=None if spots[j['name']][1] is None else rnd(spots[j['name']][1]),
                                               points=[dict(what=w_, u=round(q[0], 2), v=round(q[1], 2)) for w_, q in j['points']],
                                               runs=[[rnd(q) for q in run] for run in j['runs']],
                                               taps=[rnd(t) for t in j['taps']]) for j in r['joints']]
            out['boards'][b]['crossings'] = [dict(a=x, b=y, u=round(q[0], 2), v=round(q[1], 2)) for x, y, q in r['crossings']]
            out['boards'][b]['run_length_mm'] = round(r['run_length'])
    return out


AXIS_TEXT = 2.4               # mm: the coils' axis notes on B09 (not printed on the board)


def axis_labels(d) -> list:
    """each coil's axis note for B09 ('axis: up', 'axis: across', 'axis: front to back') as outlines: inside the coil
    under or over its name where it fits clear of its slots and leads, else beside it, clear of everything on the board
    and of the notes placed before it; upright, else turned along the coil"""
    holes = [Point(w_['u'], w_['v']).buffer(WIRE_D / 2 + 0.5).union(w_['text_poly']) for w_ in d['wires']]
    busy = unary_union([p['whole'] for p in d['parts']] + holes + [m['poly'] for m in d['marks']] +
                       [Point(f).buffer(B.FOOT['tube_od'] / 2) for f in d['feet']]).buffer(0.6)
    board = sbox(1.0, 1.0, d['w'] - 1.0, d['h'] - 1.0)
    out = []
    for p in d['parts']:
        if not p['family'].endswith('coil'):
            continue
        s = {'n': 'axis: up', 'u': 'axis: across', 'v': 'axis: front to back'}[p['axis']]
        own = unary_union([p['text_poly']] + p['slots'] + [Point(q).buffer(LEAD_D / 2) for q in p['leads']]).buffer(0.8)
        cu, cv = p['centre']
        tx0, ty0, tx1, ty1 = p['text_poly'].bounds
        wx0, wy0, wx1, wy1 = p['whole'].bounds
        found = None
        for ang in (0.0, 90.0):
            bx0, by0, bx1, by1 = _text_at_origin(s, AXIS_TEXT, ang).bounds
            tw, th = bx1 - bx0, by1 - by0
            inside = [(cu, ty0 - 1.5 - th / 2), (cu, ty1 + 1.5 + th / 2)]
            beside = [(cu, wy0 - 1.5 - th / 2), (cu, wy1 + 1.5 + th / 2), (wx1 + 1.5 + tw / 2, cv), (wx0 - 1.5 - tw / 2, cv)]
            for c in inside:
                tp = text_poly(s, AXIS_TEXT, c, ang)
                if p['footprint'].buffer(-1.0).contains(tp) and not tp.intersects(own):
                    found = tp
                    break
            for c in ([] if found else beside):
                tp = text_poly(s, AXIS_TEXT, c, ang)
                if board.contains(tp) and not tp.intersects(busy) and not any(tp.intersects(o) for o in out):
                    found = tp
                    break
            if found:
                break
        if found is None:
            raise ValueError('%s: no room on B09 for its axis note' % p['id'])
        out.append(found)
    return out


def draw(L, path):
    """B09: the board seen from above (its face, with the markings), the front at the bottom of the sheet; Rw's heat sink in
    front of it and the line a coil's body stays behind"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly, Rectangle, Circle
    b, d, bb = 'X', L['X'], B.board_box()
    (px0, _, _), (px1, py1, _) = B.heat_sink_box()
    gap, u0, u1 = bb['y0'] - py1, px0 - bb['x0'], px1 - bb['x0']   # the board's front edge to Rw's heat sink; the heat sink across
    fig, ax = plt.subplots(1, 1, figsize=(11.7, 14.2))
    ax.set_aspect('equal')
    ax.set_xlim(-12, d['w'] + 12)
    ax.set_ylim(-gap - 16, d['h'] + 14)
    ax.axis('off')
    ax.add_patch(Rectangle((u0, -gap - B.HEATSINK['t']), u1 - u0, B.HEATSINK['t'], facecolor='#9aa7b4', edgecolor='none'))
    ax.text((u0 + u1) / 2, -gap - B.HEATSINK['t'] - 2.0, 'FRONT: Rw\'s heat sink on the baffle, above the board and %g mm in front of it'
            % round(gap, 1), ha='center', va='top', fontsize=8)
    ax.plot([u0, u1], [ALU_GAP - gap] * 2, color='#8a5a00', lw=0.8, ls=':', zorder=4)
    ax.text(u1 + 1.0, ALU_GAP - gap, 'coils behind:\n%g from the heat sink' % ALU_GAP, ha='left', va='center', fontsize=6.5,
            color='#8a5a00', zorder=4)
    ax.text(d['w'] / 2, d['h'] + 3.0, 'BACK: the binding posts; the drivers\' wires come down here', ha='center',
            va='bottom', fontsize=8)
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
    for tp in axis_labels(d):
        fill(tp, '#8a5a00', z=4)
    for w_ in d['wires']:
        ax.add_patch(Circle((w_['u'], w_['v']), WIRE_D / 2, facecolor='white', edgecolor='#1a1a1a', lw=0.9, zorder=3))
        fill(w_['text_poly'], '#1a1a1a', z=3)
    for m in d['marks']:
        fill(m['poly'], '#1a1a1a', z=3)
    for f, on in zip(d['feet'], d['feet_on']):
        ax.add_patch(Circle(f, B.FOOT['tube_od'] / 2, facecolor='none', edgecolor='#2e7d32', lw=1.0,
                            ls='--' if on == 'block' else '-', zorder=3))
        ax.add_patch(Circle(f, 4.0, facecolor='white', edgecolor='#2e7d32', lw=1.0, zorder=3))
    ax.set_title('Board %s (%s): %g across x %g front to back, face up on the floor of the bottom compartment, its face '
                 '%.1f mm above the inner floor.\nSeen from above (the face with the markings), the front at the bottom. '
                 'Red: cable-tie slots; blue: lead holes; green: feet (dashed on a corner block, solid on the floor).' %
                 (b, d['title'].lower(), d['w'], d['h'], bb['z_face'] - (B.ZB + B.T)), fontsize=9, loc='left')
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    L = layout()
    R = routes(L)
    pr = problems(L) + joint_problems(L, R)
    with open(os.path.join(HERE, 'board_layout.json'), 'w', encoding='utf-8') as fh:
        json.dump(dict(to_json(L, R), problems=pr), fh, indent=0)
    os.makedirs(os.path.join(HERE, 'drawings'), exist_ok=True)
    draw(L, os.path.join(HERE, 'drawings', 'B09_boards.png'))
    return L, pr


if __name__ == '__main__':
    _, pr = main()
    print('problems:', pr if pr else 'none')
