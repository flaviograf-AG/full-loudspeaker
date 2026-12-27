"""board_wiring.py - the wiring sheets of the crossover, for a first-time builder. B10: the printed board (one since
2026-12-26, spec 5.2, lying face up on the floor of the bottom compartment) seen from its parts side and from its solder
side (turned over), every solder joint coloured and named, every wire's far end at its hole, with the joints' table. B11:
the bottom compartment in side section and in plan, from the amplifier's cable at the posts to the drivers, with each
run's length.

Owner (2026-12-25): "make evident (like for dummies) how things should be connected/welded, from where, and with which
polarity in each part, making evident too where is the amplifier cable coming".

Reads box/board_layout.json (board_layout.py: the parts, holes, joints and their runs under the board) and box_layout.py
(where the board, the posts, the braces and their wire hole, Rw's plate, the woofer and the top's cable hole sit). Writes
box/drawings/B10_wiring_board.png and B11_wiring_overview.png. wire_runs() models each wire that leaves the board, from its
hole to its far end; wire_lengths_m() gives the four runs' lengths from it (spec 5.2: "lengths from the model"), and B11
quotes them; wire_cuts_m() gives each wire's own (the build guide cuts the woofer's red and black wires to theirs), and
woofer_loops() what of the woofer's wires stays free past their last tie, the service loop the guide leaves untrimmed. Each
joint's colour comes with it from board_layout.json (red and black for the amplifier's + and - sides, the default
categorical palette's slots in fixed order for the rest); each joint is also named on the sheet, so nothing
rests on colour alone. Every number in the text (the stand-off, the depth allowed under the board, the resistors' raise,
the wire lengths) comes from the same files.

Prior art checked: WireViz (harness diagrams; needs Graphviz, and draws connectors and cables, not parts on a plate),
schemdraw (schematics, which is not what was asked), Fritzing (hand-drawn, no data input). Matplotlib, as the board
drawing B09 (board_layout.draw), drawing from the same data as the print; textwrap for the notes.
"""
import json
import math
import os
import sys
import textwrap

import matplotlib

matplotlib.use('Agg')
import matplotlib.patheffects as pe                                   # noqa: E402
import matplotlib.pyplot as plt                                       # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon as MPoly, Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402

LAY = json.load(open(os.path.join(HERE, 'board_layout.json'), encoding='utf-8'))
BOM = {p['part']: p for p in json.load(open(os.path.join(HERE, '..', 'analysis', 'parts_bom.json'), encoding='utf-8'))['parts']}
OUT = os.path.join(HERE, 'drawings')
D_X = LAY['boards']['X']

_KIND_COL = {j['kind']: j['colour'] for d in LAY['boards'].values() for j in d['joints']}
RED, BLACK, GREY, CORD = _KIND_COL['plus'], _KIND_COL['gnd'], '#8a8a8a', '#7a4b2a'
BOARD_FC, BOARD_EC, MARK_C = '#dcd9d2', '#4d4d4d', '#b9b5ac'
COPPER, COPPER_D, IRON, BOBBIN = '#c77a3d', '#9c5a2a', '#6b6f75', '#2b2b2b'
CAP_COL = {'bipolar': ('#2f3d4f', 'white'), 'film': ('#e3c35a', BLACK)}          # telling types apart, not the real colours
RES_FC = '#f4f2ec'
MDF_FC, MDF_EC = '#dccb9f', '#8b7a55'
FS = 8.0

# where each wire that leaves the board goes or comes from; the coax's twin cords: the conductor with the stripe or rib
# (or the red one) lands on the + terminal
HOLE_TEXT = {      # label: (the wire, where it goes or comes from, its colour, the short tag beside it)
    'IN+': ('red wire', 'from the red (+) post', RED, 'from the red post (+)'),
    'IN-': ('black wire', 'from the black (-) post', BLACK, 'from the black post (-)'),
    'WOOF+': ('red wire', 'to the woofer\'s + terminal', RED, 'to the woofer + (red)'),
    'WOOF-': ('black wire', 'to the woofer\'s - terminal', BLACK, 'to the woofer - (black)'),
    'RW': ('wire', 'to Rw on its plate on the baffle, either tag', GREY, 'to Rw'),
    'W+': ('W cord, marked conductor', 'to the coax\'s W (cone) + terminal', CORD, 'to the coax W+ (marked)'),
    'W-': ('W cord, plain conductor', 'to the coax\'s W (cone) - terminal', CORD, 'to the coax W- (plain)'),
    'T+': ('T cord, marked conductor', 'to the coax\'s T (tweeter) + terminal', CORD, 'to the coax T+ (marked)'),
    'T-': ('T cord, plain conductor', 'to the coax\'s T (tweeter) - terminal', CORD, 'to the coax T- (plain)'),
}


def joint_colours(d):
    return {j['name']: j['colour'] for j in d['joints']}


def part_value(pid):
    p = BOM[pid]
    it = p['items'][0]
    unit = {'mH': 'mH', 'uF': '\u00b5F', 'ohm': '\u03a9'}[p['unit']]
    return '%g %s' % (it['value'], unit), p['family']


def fill(ax, polys, fc, ec='none', lw=0.0, z=2, mirror=None):
    for rings in polys:
        ring = rings[0] if mirror is None else [(mirror - u, v) for u, v in rings[0]]
        ax.add_patch(MPoly(ring, closed=True, facecolor=fc, edgecolor=ec, lw=lw, zorder=z))
        for hole in rings[1:]:
            hole = hole if mirror is None else [(mirror - u, v) for u, v in hole]
            ax.add_patch(MPoly(hole, closed=True, facecolor=BOARD_FC, edgecolor='none', zorder=z + 0.05))


# ------------------------------------------------------------------ the parts side
def draw_part(ax, p):
    """the part as it looks from above the board, roughly to scale; its leads to its lead holes"""
    val, fam = part_value(p['id'])
    ring = p['footprint'][0][0]
    us, vs = [q[0] for q in ring], [q[1] for q in ring]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    lead_from = []
    if fam.endswith('coil') and p['axis'] == 'n':                 # a flat coil seen from above: its winding round a bore
        r = (u1 - u0) / 2
        ax.add_patch(Circle((cu, cv), r, facecolor=COPPER, edgecolor=COPPER_D, lw=1.0, zorder=5))
        for k in range(1, 6):
            ax.add_patch(Circle((cu, cv), r * (1 - 0.1 * k), facecolor='none', edgecolor=COPPER_D, lw=0.35, zorder=5.1))
        if fam == 'iron_coil':                                    # the H-core's top disc
            ax.add_patch(Circle((cu, cv), r * 0.98, facecolor=IRON, edgecolor='#3d4045', lw=0.8, zorder=5.2, alpha=0.88))
            ax.add_patch(Circle((cu, cv), r * 0.12, facecolor='#2a2c30', edgecolor='none', zorder=5.3))
        else:
            ax.add_patch(Circle((cu, cv), r * 0.38, facecolor=BOBBIN, edgecolor='none', zorder=5.2))
        a = math.radians(-50)
        lead_from = [(cu + r * 0.92 * math.cos(a), cv + r * 0.92 * math.sin(a)),
                     (cu + r * 0.75 * math.cos(a - 0.35), cv + r * 0.75 * math.sin(a - 0.35))]
    elif fam.endswith('coil'):                                    # lying on its side: turns across its axis
        along_u = p['axis'] == 'u'
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, facecolor=COPPER, edgecolor=COPPER_D, lw=1.0, zorder=5))
        n = 14
        for k in range(1, n):
            if along_u:
                x = u0 + (u1 - u0) * k / n
                ax.plot([x, x], [v0, v1], color=COPPER_D, lw=0.35, zorder=5.1)
            else:
                y = v0 + (v1 - v0) * k / n
                ax.plot([u0, u1], [y, y], color=COPPER_D, lw=0.35, zorder=5.1)
        cap = IRON if fam == 'iron_coil' else BOBBIN
        t = 3.0
        if along_u:
            for x in (u0, u1 - t):
                ax.add_patch(Rectangle((x, v0 - 1), t, v1 - v0 + 2, facecolor=cap, edgecolor='none', zorder=5.2))
        else:
            for y in (v0, v1 - t):
                ax.add_patch(Rectangle((u0 - 1, y), u1 - u0 + 2, t, facecolor=cap, edgecolor='none', zorder=5.2))
        lead_from = [(u1 - 4.0, v0 + 1.0), (u1 - 12.0, v0 + 1.0)] if along_u else [(u1 - 1.0, v0 + 4.0), (u1 - 1.0, v0 + 12.0)]
    elif fam in CAP_COL:                                          # a capacitor lying down, leads from its ends
        fc, tc = CAP_COL[fam]
        ax.add_patch(FancyBboxPatch((u0, v0), u1 - u0, v1 - v0, boxstyle='round,pad=0,rounding_size=%.1f' %
                                    (min(u1 - u0, v1 - v0) * 0.35), facecolor=fc, edgecolor=BLACK, lw=0.8, zorder=5))
        lead_from = [(u0, cv), (u1, cv)] if p['axis'] == 'u' else [(cu, v0), (cu, v1)]
    else:                                                         # a 20 W ceramic resistor, raised on its leads
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, facecolor=RES_FC, edgecolor='#7d7a70', lw=0.9, zorder=5))
        ax.add_patch(Rectangle((u0 + 2, v0 + 2), u1 - u0 - 4, v1 - v0 - 4, facecolor='none', edgecolor='#c9c5b8', lw=0.5,
                               zorder=5.1))
        lead_from = [(u0, cv), (u1, cv)] if p['axis'] == 'u' else [(cu, v0), (cu, v1)]
    # leads: to the nearer lead hole each
    holes = list(p['leads'])
    if math.dist(lead_from[0], holes[0]) + math.dist(lead_from[1], holes[1]) > \
            math.dist(lead_from[0], holes[1]) + math.dist(lead_from[1], holes[0]):
        holes = holes[::-1]
    for a, q in zip(lead_from, holes):
        ax.plot([a[0], q[0]], [a[1], q[1]], color=COPPER if fam.endswith('coil') else '#9a9a9a', lw=1.3, zorder=4.8,
                solid_capstyle='round')
        ax.add_patch(Circle(q, 1.25, facecolor='#3a3a3a', edgecolor='none', zorder=4.7))
    # its name and value on it
    big = fam.endswith('coil') and p['axis'] == 'n'
    tc = 'white' if (fam == 'iron_coil' or fam == 'bipolar' or (fam == 'air_coil' and not big)) else BLACK
    rot = 90 if (v1 - v0) > (u1 - u0) * 1.3 else 0
    txt = '%s\n%s' % (p['id'], val)
    if fam.startswith('resistor'):
        txt += '\n%g mm off the board' % LAY['resistor_raise']
    box = dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.85) if fam.endswith('coil') else None
    ax.text(cu, cv, txt, ha='center', va='center', fontsize=FS - 0.5, color=BLACK if box else tc, zorder=6, rotation=rot,
            fontweight='bold', linespacing=1.1, bbox=box)


def seg_dist(p, a, c):
    """the distance from point p to the segment a-c"""
    dx, dy = c[0] - a[0], c[1] - a[1]
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def lead_labels(d, mx):
    """where each lead's name goes on the solder side, beside its dot: {(joint, point index): (x, y, ha, va)}. Of the four
    diagonal places, the one whose (estimated) middle lies furthest from the other dots, the runs, the joints' names and
    the lead names placed before it"""
    dots = [mx((p['u'], p['v'])) for j in d['joints'] for p in j['points']]
    segs = [(mx(a), mx(c)) for j in d['joints'] for run in j['runs'] for a, c in zip(run[:-1], run[1:])]
    taken = [mx(j['label_at']) for j in d['joints']]
    out = {}
    for j in d['joints']:
        for k, p in enumerate(j['points']):
            if p['what'].endswith('hole'):
                continue
            c, n = mx((p['u'], p['v'])), len(p['what'])
            score = lambda q: min([math.dist(q, z) for z in dots if z != c] + [math.dist(q, z) for z in taken] +
                                  [seg_dist(q, a, b) for a, b in segs])
            sx, sy = max(((1, 1), (-1, 1), (1, -1), (-1, -1)), key=lambda s_: score((c[0] + s_[0] * (2.6 + 1.0 * n), c[1] + s_[1] * 4.0)))
            taken.append((c[0] + sx * (2.6 + 1.0 * n), c[1] + sy * 4.0))
            out[(j['name'], k)] = (c[0] + sx * 2.6, c[1] + sy * 2.4, 'left' if sx > 0 else 'right', 'bottom' if sy > 0 else 'top')
    return out


def wire_line(ax, pts, col, lw=3.2, z=4.0):
    """a wire, with a white edge so that where two cross the one drawn later shows on top"""
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=col, lw=lw, zorder=z, solid_capstyle='round', solid_joinstyle='round',
            path_effects=[pe.Stroke(linewidth=lw + 1.4, foreground='white'), pe.Normal()])


def board_frame(ax, d):
    """both board views on one scale: the board, the wires' tags past its back edge, Rw's pair past its front edge"""
    ax.set_xlim(-8, d['w'] + 8)
    ax.set_ylim(-24, d['h'] + 80)
    ax.set_aspect('equal')
    ax.set_anchor('N')
    ax.axis('off')


def crossing_pair(d):
    """the post pair: {IN+/IN-: (u of its hole, u of its post on the sheet)}, and whether the two wires cross. The red post
    is the left one seen from the front (x -12.5, box_layout's posts), drawn over the pair's left hole"""
    ins = {w_['label']: w_['u'] for w_ in d['wires'] if w_['label'] in ('IN+', 'IN-')}
    u_l, u_r = sorted(ins.values())
    return {'IN+': (ins['IN+'], u_l), 'IN-': (ins['IN-'], u_r)}, ins['IN+'] > ins['IN-']


# ------------------------------------------------------------------ B10, the parts side
POST_V = 34.0                 # the posts drawn this far past the board's back edge, over the post pair's holes
TAG_V = 11.0                  # the other wires' tags start this far past it


def panel_parts(ax, d):
    w, h = d['w'], d['h']
    ax.add_patch(Rectangle((0, 0), w, h, facecolor=BOARD_FC, edgecolor=BOARD_EC, lw=1.4, zorder=1))
    for p in d['parts']:
        fill(ax, p['groove'], MARK_C, z=2)
    for m in d['marks']:
        fill(ax, m['poly'], '#8f8a7f', z=2)
    for f in d['feet']:                                           # the screw down each foot, from this side
        ax.add_patch(Circle(f, 4.0, facecolor='#9aa0a6', edgecolor='#555', lw=0.8, zorder=3))
        ax.plot([f[0] - 2.2, f[0] + 2.2], [f[1], f[1]], color='#444', lw=0.9, zorder=3.1)
        ax.plot([f[0], f[0]], [f[1] - 2.2, f[1] + 2.2], color='#444', lw=0.9, zorder=3.1)
    for p in d['parts']:
        draw_part(ax, p)
    # the wires, up through their holes: the drivers' over the back edge to their tags, Rw's over the front edge
    for wv in d['wires']:
        lab, u, v = wv['label'], wv['u'], wv['v']
        back = v > h / 2
        ax.add_patch(Circle((u, v), LAY['wire_d'] / 2, facecolor='#333', edgecolor='none', zorder=3))
        ax.text(u, v - 4.2 if back else v + 4.2, lab, ha='center', va='top' if back else 'bottom', fontsize=FS - 1,
                fontweight='bold', zorder=6, color=BLACK, bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.85))
        if back and lab not in ('IN+', 'IN-'):
            wire_line(ax, [(u, v), (u, h + 9)], HOLE_TEXT[lab][2])
            ax.text(u, h + TAG_V, HOLE_TEXT[lab][3], rotation=90, ha='center', va='bottom', fontsize=FS, color=BLACK, zorder=6,
                    fontweight='bold')
    # the post pair: up off the back edge and over to the posts (the red one on the left), crossing if its holes are swapped
    pair, crosses = crossing_pair(d)
    vp = h + POST_V
    v_in = next(w_['v'] for w_ in d['wires'] if w_['label'] == 'IN+')
    for lab, col in (('IN-', BLACK), ('IN+', RED)):              # red last: over the black where they cross
        u, up = pair[lab]
        wire_line(ax, [(u, v_in), (u, h + 9), (up, vp - 9), (up, vp)], col, z=4.2 if lab == 'IN+' else 4.1)
    for lab, col, s_ in (('IN+', RED, '+'), ('IN-', BLACK, '-')):
        up = pair[lab][1]
        ax.add_patch(Circle((up, vp), 5.0, facecolor=col, edgecolor='#333', lw=0.8, zorder=6))
        ax.text(up, vp, s_, color='white', ha='center', va='center', fontsize=FS + 2, fontweight='bold', zorder=7)
    u_mid = sum(up for _, up in pair.values()) / 2
    ax.text(u_mid, vp + 7, 'the binding posts\n(back wall): red +\non the LEFT' + (',\nso the pair\ncrosses once,\nin the air'
                                                                                if crosses else ''),
            ha='center', va='bottom', fontsize=FS - 1, fontweight='bold', linespacing=1.1, zorder=6)
    rz = sorted(w_['u'] for w_ in d['wires'] if w_['label'] == 'RW')
    v_rz = next(w_['v'] for w_ in d['wires'] if w_['label'] == 'RW')
    for u in rz:
        wire_line(ax, [(u, v_rz), (u, -9)], GREY)
    ax.text(sum(rz) / len(rz), -11, 'both to Rw\'s two tags, on its plate on the baffle\n(in front of the board): either way round',
            ha='center', va='top', fontsize=FS, fontweight='bold', zorder=6)
    ax.text(-6, -11, 'FRONT\n(baffle)', ha='left', va='top', fontsize=FS - 1, color='#555')
    ax.text(-6, h + 3, 'BACK', ha='left', va='bottom', fontsize=FS - 1, color='#555')
    board_frame(ax, d)
    ax.set_title('PARTS SIDE, from above: the board as it lies on the floor of the\nbottom compartment, the front (the baffle) at '
                 'the bottom. Each part sits\non its outline; the wires come up through their holes on this side.',
                 fontsize=FS + 1.5, loc='left', fontweight='bold')


# ------------------------------------------------------------------ B10, the solder side
def panel_solder(ax, d):
    w, h = d['w'], d['h']
    cols = joint_colours(d)
    mx = lambda q: (w - q[0], q[1])                               # turned over left to right: u -> w - u
    ax.add_patch(Rectangle((0, 0), w, h, facecolor=BOARD_FC, edgecolor=BOARD_EC, lw=1.4, zorder=1))
    rim = LAY['rim']['w']
    ax.add_patch(Rectangle((0, 0), w, h, facecolor='none', edgecolor='#a8a39a', lw=rim * 2.2, zorder=1.2))
    for f, on in zip(d['feet'], d['feet_on']):
        c = mx(f)
        ax.add_patch(Circle(c, LAY['foot']['tube_od'] / 2, facecolor='#c9c5bc', edgecolor='#555', lw=0.9, zorder=3))
        ax.add_patch(Circle(c, LAY['grommet']['od'] / 2, facecolor='#262626', edgecolor='none', zorder=3.1))
        ax.text(c[0], c[1] - 8.2, 'foot' if on == 'block' else 'foot\n(floor)', ha='center', va='top', fontsize=FS - 2,
                color='#555', zorder=3)
    # runs: each joint's bent leads and wire offcuts, with a white edge so that a crossing shows which passes over
    for j in d['joints']:
        for run in j['runs']:
            wire_line(ax, [mx(q) for q in run], cols[j['name']], lw=3.0)
    # where each joint is soldered: every lead and wire hole of it, each lead named beside its dot
    names = lead_labels(d, mx)
    for j in d['joints']:
        for k, pt in enumerate(j['points']):
            c = mx((pt['u'], pt['v']))
            hole = pt['what'].endswith('hole')
            ax.add_patch(Circle(c, 2.6 if hole else 2.0, facecolor='#d7dadd', edgecolor=cols[j['name']], lw=1.4, zorder=5))
            if not hole:
                x, y, ha, va = names[(j['name'], k)]
                ax.text(x, y, pt['what'], ha=ha, va=va, fontsize=FS - 2, color=BLACK, zorder=6, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.08', fc='white', ec='none', alpha=0.8))
        for t in j['taps']:                                       # a run soldered onto another run of its joint
            ax.add_patch(Circle(mx(t), 1.9, facecolor=cols[j['name']], edgecolor='white', lw=1.0, zorder=5))
    # the joint names, where board_layout.label_spots put them, with a leader where it put one (label_lead: T1)
    for j in d['joints']:
        m = mx(j['label_at'])
        if j['label_lead']:
            a = mx(j['label_lead'])
            ax.plot([m[0], a[0]], [m[1], a[1]], color=BLACK, lw=0.7, zorder=6.5)
        ax.text(m[0], m[1], j['name'], ha='center', va='center', fontsize=FS - 0.5, fontweight='bold', zorder=7,
                color=BLACK, bbox=dict(boxstyle='round,pad=0.25', fc='white', ec=cols[j['name']], lw=1.6))
    for x in d['crossings']:
        c = mx((x['u'], x['v']))
        ax.add_patch(Circle(c, 4.2, facecolor='none', edgecolor='#555', lw=0.9, ls=(0, (2, 1.5)), zorder=7))
    # the wires through their holes, off the edge they leave over; the back strip's names under their holes, Rw's pair's
    # beside them, outwards (their joints' runs come to them from behind)
    rz_mid = sum(w_['u'] for w_ in d['wires'] if w_['label'] == 'RW') / 2
    for wv in d['wires']:
        lab = wv['label']
        c = mx((wv['u'], wv['v']))
        back = wv['v'] > h / 2
        wire_line(ax, [c, (c[0], h + 9 if back else -9)], HOLE_TEXT[lab][2], z=4.5)
        if back:
            at, ha, va = (c[0], c[1] - 4.2), 'center', 'top'
        else:
            out_ = 1.0 if c[0] > w - rz_mid else -1.0
            at, ha, va = (c[0] + out_ * 4.0, c[1]), 'left' if out_ > 0 else 'right', 'center'
        ax.text(at[0], at[1], lab, ha=ha, va=va, fontsize=FS - 1, fontweight='bold', zorder=6,
                bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.85))
    ax.text(w / 2, h + 20, 'A dot: solder there. A filled dot on a line: solder the end of that run onto the\nline there '
            '(strip 5 mm). A dashed ring: two runs cross, one over the other in its\nsleeve. The wires come up on the parts '
            'side: here only their ends are soldered.', ha='center', va='bottom', fontsize=FS - 0.5, linespacing=1.3)
    ax.text(-6, -11, 'FRONT\n(baffle)', ha='left', va='top', fontsize=FS - 1, color='#555')
    board_frame(ax, d)
    ax.set_title('SOLDER SIDE: the same board turned over, left to right (what was on\nthe left is now on the right), the front '
                 'still at the bottom. Each coloured\nline is one joint: bend the sleeved leads along it, and solder at every dot.',
                 fontsize=FS + 1.5, loc='left', fontweight='bold')


def joint_text(j):
    names = []
    for m in j['members']:
        if m in HOLE_TEXT:
            what, where = HOLE_TEXT[m][:2]
            names.append('the %s %s (hole %s)' % (what, where, m))
        else:
            names.append('%s %s' % (m, part_value(m)[0]))
    return ', '.join(names)


def panel_notes(ax, d):
    """the joints' table, then the notes"""
    ax.axis('off')
    cols = joint_colours(d)
    line = lambda fs: fs * 1.25 / 72.0 / (ax.get_position().height * ax.figure.get_figheight())   # a text line, in axes
    y = 1.0
    ax.text(0, y, 'THE JOINTS (under the board)', fontsize=FS + 2, fontweight='bold', va='top', transform=ax.transAxes)
    y -= 0.03
    for j in d['joints']:
        ax.add_patch(Rectangle((0.0, y - line(FS) * 0.85), 0.045, line(FS) * 0.75, color=cols[j['name']], transform=ax.transAxes))
        ax.text(0.06, y, j['name'], fontsize=FS + 0.3, fontweight='bold', va='top', transform=ax.transAxes)
        rows = textwrap.wrap(joint_text(j), 54)
        ax.text(0.17, y, '\n'.join(rows), fontsize=FS - 0.5, va='top', transform=ax.transAxes, linespacing=1.25)
        y -= line(FS - 0.5) * len(rows) + 0.007
    hot = [j['name'] for j in d['joints'] if {'W-', 'T-'} & set(j['members'])]
    _, crosses = crossing_pair(d)
    notes = [
        'SOLDER, don\'t weld: a 60 W iron or more for the thick coil wire.',
        'NO PART ON THIS BOARD HAS A POLARITY. Coils, resistors and these capacitors (Jantzen ECap are bipolar, Cross Caps '
        'are film) go either way round. Only the wires have a polarity: red = the amplifier\'s +, black = its -, and each '
        'driver\'s + terminal as named at its hole.',
        'Push each lead through its hole, slide heat-shrink over it, bend it along its line on the solder side and solder. '
        'Where a lead does not reach, bridge with insulated solid wire, stripped at its ends only. The two 20 W resistors '
        'stand %g mm off the board on their leads.' % LAY['resistor_raise'],
        'EVERY RUN IS INSULATED; only the solder points are bare. Runs of different joints keep their sleeves apart. Keep '
        'everything under the board within %g mm of it: over the corner blocks it stands %.1f mm off them.'
        % (LAY['under_max'], LAY['foot']['standoff']),
    ]
    if crosses:
        notes.append('THE POST PAIR CROSSES ONCE, IN THE AIR: hole IN- is left of hole IN+, but the red (+) post is on the '
                     'left, seen from the front. Red to IN+, black to IN-, whatever it looks like.')
    notes += ['THE COAX IS WIRED REVERSED ON PURPOSE: its sections\' hot sides (%s) go to its - terminals (holes W-, T-). '
              'The crossover was designed that way; "correcting" it cancels the sound near 220 Hz.' % ', '.join(hot),
              'Rw (50 W) is not on the board: it sits on the aluminium plate on the baffle\'s inner face, in front of the '
              'board. Its two wires come back to the RW holes.',
              'Where each wire goes in the box, and how long it is: sheet B11.']
    y -= 0.02
    for n in notes:
        rows = textwrap.wrap(n, 66)
        ax.text(0, y, '\n'.join(rows), fontsize=FS - 0.3, va='top', transform=ax.transAxes, linespacing=1.25)
        y -= line(FS - 0.3) * len(rows) + 0.008


def sheet_board(path):
    d = D_X
    fig = plt.figure(figsize=(16.5, 11.7))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 0.76], wspace=0.03, left=0.012, right=0.99, top=0.885, bottom=0.015)
    fig.suptitle('The crossover board: wiring. Every value and joint from box/board_layout.json, as printed.',
                 fontsize=FS + 5, fontweight='bold', x=0.012, y=0.975, ha='left')
    panel_parts(fig.add_subplot(gs[0, 0]), d)
    panel_solder(fig.add_subplot(gs[0, 1]), d)
    panel_notes(fig.add_subplot(gs[0, 2]), d)
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ------------------------------------------------------------------ the wires that leave the board, modelled
RUN_KEYS = ('post_pair', 'woofer_pair', 'rw_pair', 'coax_cords')
# The woofer's terminals (SB23MFCL45-4, 2026-12-27): two tags 180 degrees apart, the + one marked red, as the data sheet's
# photograph from the side shows them. SB's 3D model leaves the tags out; the photograph, scaled on the Ø234 frame, puts them
# about 40 behind the flange's back and 86 off the axis, and the model has the basket's arms' shoulders there (41.5 behind, r 85
# to 87, on the bolt holes' angles): good to about 3 mm, to be checked on the woofer in hand. In the box the woofer is turned
# WOOFER_BOLT_ROT (22.5 deg), so the pair can sit 22.5 deg off the vertical (79.5 under and over the axis) or off the level
# line (32.9). Off the vertical, the lower tag is just over the upper brace and the upper one just under the top, each wire's
# route ending 31 mm from the cut-out's edge; off the level line the upper tag sits beside the cut-out, where the T-nuts'
# flanges leave 1.8 mm to the side wall, and its route's last leg would be 49 mm. So: the + tag at the bolt hole 22.5 deg
# left of straight down seen from the front (on the left, as the red post), the - tag opposite, 22.5 deg right of straight
# up. The mirror image is as good and gives the same lengths.
WOOFER_TERM_BEHIND, WOOFER_TERM_R = 41.5, 86.0


def woofer_terminals() -> dict:
    """the woofer's + and - terminals (their bosses' centres), head coordinates: WOOFER_TERM_BEHIND behind the flange's back
    (WOOFER_INSET behind the baffle's face) and WOOFER_TERM_R off the axis; the + one WOOFER_BOLT_ROT left of straight down seen from the front,
    the - one opposite"""
    a = math.radians(B.WOOFER_BOLT_ROT)
    dx, dz, y = WOOFER_TERM_R * math.sin(a), WOOFER_TERM_R * math.cos(a), B.Y0 + B.WOOFER_INSET + WOOFER_TERM_BEHIND
    return {'+': (B.WOOFER_X - dx, y, B.WOOFER_Z - dz), '-': (B.WOOFER_X + dx, y, B.WOOFER_Z + dz)}


GUIDE_CLEAR = 6.0         # mm: the woofer's - wire, under the top, this far off the inner cable guide's lip (Ø56)


def cutout_edge(x: float, up: bool) -> tuple:
    """the point on the baffle's inner face at the woofer's cut-out's edge straight under (up: over) x"""
    h = math.sqrt((B.WOOFER_CUTOUT_D / 2) ** 2 - (x - B.WOOFER_X) ** 2)
    return x, B.Y0 + B.TB, B.WOOFER_Z + (h if up else -h)


def wire_runs() -> dict:
    """each wire that leaves the board, by run: [(its hole's label, its path)], the path a polyline in head coordinates from
    its hole on the board's face to its far end.
    post_pair: IN+ and IN- straight to their posts' studs' inner ends (the red + post the left one seen from the front, at
    x -12.5), as board_layout.post_wire_m has it.
    woofer_pair: WOOF+ and WOOF- straight to the braces' wire hole on the lower brace's underside, up the back wall through
    both braces' Ø16 holes to the upper brace's top face; from there tied down (review of 2026-12-26) to its terminal
    (woofer_terminals): WOOF+ forward along the brace's front-to-back bar to the baffle, along the front rail to under its
    terminal and up the baffle's inner face to the cut-out's edge; WOOF- on up beside the back wall with the coax's cords
    to under the top, along the back wall to GUIDE_CLEAR past the inner cable guide's lip, forward under the top to the
    baffle, along it to over its terminal and down the baffle to the cut-out's edge; from the edge each straight to its
    terminal (31 mm, over the basket). That is where each wire lies; the ties stop WOOFER_TIES_STOP short of the terminal,
    and the wire is left as cut, its service loop (woofer_loops).
    rw_pair: each RW hole straight to the nearer of Rw's tags (the ends of its body, on its middle; either way round).
    coax_cords: W+, W-, T+, T- as the woofer's pair up to the upper brace's top face, then straight to the top's cable hole
    on the top's outer face (the head's part of each cord beyond it comes with the head).
    The bends round each lead-out and the strip at each end are in the 0.1 m that cut_m adds; on the woofer's pair that
    0.1 m and the rounding up stay at the terminal as its service loop (woofer_loops)."""
    bb = B.board_box()
    posts = sorted((h for h in B.holes() if h.what == 'binding post'), key=lambda h: h.x)
    stud = {lab: (h.x, h.y - B.POST_STUD, h.z) for lab, h in zip(('IN+', 'IN-'), posts)}
    wx, wy = B.wire_hole_xy()
    braces = B.braces()
    up_from, up_to = (wx, wy, min(b for _, _, b in braces)), (wx, wy, max(t for _, t, _ in braces))
    (rx0, ry0, rz0), (rx1, ry1, rz1) = B.rw_box()
    tags = [(x, (ry0 + ry1) / 2, (rz0 + rz1) / 2) for x in (rx0, rx1)]
    cable = next(h for h in B.holes() if h.panel == 'top' and h.what.startswith('cable hole'))
    yb, z_top, term = B.Y0 + B.TB, B.ZT - B.T, woofer_terminals()
    (xp, _, _), (xm, _, _) = term['+'], term['-']
    x_by = cable.x + math.copysign(B.GUIDE_LIP_D / 2 + GUIDE_CLEAR, xm - cable.x)     # beside the guide, on the - tag's side
    tied = {'WOOF+': [up_to, (wx, yb, up_to[2]), (xp, yb, up_to[2]), cutout_edge(xp, False), term['+']],
            'WOOF-': [up_to, (wx, wy, z_top), (x_by, wy, z_top), (x_by, yb, z_top), (xm, yb, z_top), cutout_edge(xm, True),
                      term['-']]}
    out = {k: [] for k in RUN_KEYS}
    for wv in D_X['wires']:
        lab = wv['label']
        p = (bb['x0'] + wv['u'], bb['y0'] + wv['v'], bb['z_face'])
        if lab in stud:
            out['post_pair'].append((lab, [p, stud[lab]]))
        elif lab == 'RW':
            out['rw_pair'].append((lab, [p, min(tags, key=lambda t: math.dist(t, p))]))
        elif lab.startswith('WOOF'):
            out['woofer_pair'].append((lab, [p, up_from] + tied[lab]))
        else:
            out['coax_cords'].append((lab, [p, up_from, up_to, (cable.x, cable.y, cable.z)]))
    return out


def cut_m(run_mm: float) -> float:
    """m of wire to cut for a modelled run run_mm long: + 0.1 m for the bends and the strip at each end, rounded up to 0.05 m
    (on the woofer's pair what this adds is its service loop: woofer_loops)"""
    return round(math.ceil(round((run_mm / 1000.0 + 0.1) / 0.05, 9)) * 0.05, 2)


def _run_mm(pts) -> float:
    return sum(math.dist(p, q) for p, q in zip(pts[:-1], pts[1:]))


def wire_lengths_m() -> dict:
    """m of wire for each run, each wire of it: its longest modelled wire (wire_runs), cut as cut_m"""
    return {k: cut_m(max(_run_mm(pts) for _, pts in runs)) for k, runs in wire_runs().items()}


def wire_cuts_m() -> dict:
    """m of wire to cut for each wire that leaves the board, by its hole's label: its own modelled run (wire_runs), cut as
    cut_m. The guide gives the woofer's red and black wires their own lengths, since they run different ways to its two
    terminals; the two RW wires share a label, and the longer of them counts"""
    out = {}
    for runs in wire_runs().values():
        for lab, pts in runs:
            out[lab] = max(out.get(lab, 0.0), cut_m(_run_mm(pts)))
    return out


# The woofer's service loop (final review of 2026-12-26; the controller's ruling). The woofer's wires keep their cuts and are
# not trimmed at the terminals: the ties stop WOOFER_TIES_STOP along each wire's route short of its terminal, and past the
# last tie each wire runs free with what its cut leaves over its modelled run (cut_m's 0.1 m and the rounding up), folded as
# a loop and held by one tie at the last mount, clear of the cone and the basket. With it the woofer comes out of its
# cut-out on its wires, for the finish and any later repair: once the right side is glued, the cut-out is the only way in.
# The red wire's last mount comes on the upper brace's front rail where the wire turns up the baffle, the black's under the
# top, behind the baffle: the strip of baffle over the cut-out is too narrow for a mount.
WOOFER_TIES_STOP = 100.0      # mm of route, from the last tie to the terminal (the ruling's "about 100 to 120")
WOOFER_LOOP_MIN = 100.0       # mm: the least wire each loop must hold past its route (the ruling)


def woofer_loops() -> dict:
    """the woofer's wires past their last tie, by hole label: {'last_tie': the point on the wire's modelled route
    (wire_runs) WOOFER_TIES_STOP short of its terminal, head coordinates; 'spare_mm': the wire its cut (wire_cuts_m) leaves
    over that route, the loop; 'free_mm': the two together, the wire from the last tie to the terminal}"""
    cuts, out = wire_cuts_m(), {}
    for lab, pts in wire_runs()['woofer_pair']:
        back, left = pts[::-1], WOOFER_TIES_STOP
        for p, q in zip(back[:-1], back[1:]):
            seg = math.dist(p, q)
            if seg >= left:
                tie = tuple(a + left / seg * (b - a) for a, b in zip(p, q))
                break
            left -= seg
        spare = cuts[lab] * 1000.0 - _run_mm(pts)
        out[lab] = {'last_tie': tie, 'spare_mm': spare, 'free_mm': WOOFER_TIES_STOP + spare}
    return out


def run_rows() -> list:
    """B11's table of the runs: (run, its wires, where they go, the length to cut: 'x m each' where its wires are cut alike, the
    woofer's pair each wire's own, red and black, as wire_cuts_m(): its two run different ways)"""
    m, cut = wire_lengths_m(), wire_cuts_m()
    text = {
        'post_pair': ('The post pair: 1.5 mm\u00b2, red and black',
                      'the red (+) post > IN+, the black (-) post > IN-.' + (' The pair crosses once, in the air.'
                                                                                     if crossing_pair(D_X)[1] else '')),
        'woofer_pair': ('The woofer pair: 1.5 mm\u00b2, red and black',
                        'WOOF+ > the woofer\'s + terminal (red), WOOF- > its - terminal (black): up the back wall, through '
                        'each brace\'s Ø16 hole. Its two terminals sit opposite each other: the red wire forward along the '
                        'upper brace and up the baffle to the lower one (+), the black on up, under the top and down the '
                        'baffle to the upper one (-). Red %.2f m, black %.2f m. Tie both down to %g mm short of each terminal '
                        'and do not trim them: the rest is the woofer\'s service loop (docs/box-build.md, 10.1).'
                        % (cut['WOOF+'], cut['WOOF-'], WOOFER_TIES_STOP)),
        'rw_pair': ('The Rw pair: 1.5 mm\u00b2',
                    'the two RW holes > Rw\'s two tags on its plate on the baffle, either way round.'),
        'coax_cords': ('The coax\'s two flat cords, W and T',
                       'W+ / W- and T+ / T- > up the back wall through both braces\' holes, out through the top\'s cable hole '
                       'into the head (this is the length in the box).'),
    }
    length = {k: '%.2f m each' % m[k] for k in RUN_KEYS}
    length['woofer_pair'] = 'red %.2f m, black %.2f m' % (cut['WOOF+'], cut['WOOF-'])
    return [(k, text[k][0], text[k][1], length[k]) for k in RUN_KEYS]


# ------------------------------------------------------------------ B11, the whole speaker
RUN_COL = {'IN+': RED, 'IN-': BLACK, 'WOOF+': RED, 'WOOF-': BLACK, 'RW': GREY, 'W+': CORD, 'W-': CORD, 'T+': CORD, 'T-': CORD}
BUNDLE = {'WOOF+': -6.0, 'WOOF-': -3.0, 'W+': 1.0, 'T+': 4.5}      # the side section: the bundle up the back wall, spread out


def panel_section(ax, runs, lengths):
    """1. a side section through the middle, seen from the right: the front on the left"""
    Y0, D, T, TB, ZB, ZT = B.Y0, B.D, B.T, B.TB, B.ZB, B.ZT
    yi0, yi1 = Y0 + TB, Y0 + D - T
    mdf = dict(facecolor=MDF_FC, edgecolor=MDF_EC, lw=0.8, zorder=2)
    for xy, ww, hh in (((Y0, ZB), TB, B.H), ((yi1, ZB), T, B.H), ((yi0, ZT - T), yi1 - yi0, T), ((yi0, ZB), yi1 - yi0, T)):
        ax.add_patch(Rectangle(xy, ww, hh, **mdf))
    wy = B.wire_hole_xy()[1]
    hole_d = B.WIRE_HOLE_D
    for name, top, bot in B.braces():                            # the front-to-back bar is cut, with the wire hole
        ax.add_patch(Rectangle((yi0, bot), yi1 - yi0, top - bot, **mdf))
        ax.add_patch(Rectangle((wy - hole_d / 2, bot - 0.4), hole_d, top - bot + 0.8, facecolor='white', edgecolor='none',
                               zorder=2.2))
        ax.text((yi0 + wy - hole_d / 2) / 2, (top + bot) / 2, '%s brace' % name, ha='center', va='center', fontsize=FS - 1.5,
                color='#5a4d33', zorder=3)
    cb = B.CORNER_BLOCK['size']
    for y in (yi0, yi1 - cb):                                     # the corner blocks, at the sides: behind the cut
        ax.add_patch(Rectangle((y, ZB + T), cb, B.BLOCKS_H, facecolor='none', edgecolor=MDF_EC, lw=0.7, ls='--', zorder=2))
    # the woofer: on the baffle, its cut-out, its basket and motor behind, its two terminals opposite each other
    wz, r_c = B.WOOFER_Z, B.WOOFER_CUTOUT_D / 2
    ax.add_patch(Rectangle((Y0 - 0.4, wz - r_c), TB + 0.8, 2 * r_c, facecolor='white', edgecolor='none', zorder=2.2))
    ax.add_patch(Rectangle((Y0 + B.WOOFER_INSET - B.WOOFER_FLANGE_T, wz - B.WOOFER_FRAME_D / 2), B.WOOFER_FLANGE_T, B.WOOFER_FRAME_D,
                           facecolor='#9a9a9a', edgecolor='#555', lw=0.7, zorder=3))
    back = Y0 + B.WOOFER_INSET + B.WOOFER_BEHIND_FLANGE
    motor = sum(l for _, l in B.WOOFER_MOTOR)
    r_b, r_m = B.WOOFER_BASKET_R, max(r for r, _ in B.WOOFER_MOTOR)
    ax.add_patch(MPoly([(Y0 + B.WOOFER_INSET, wz + r_b), (back - motor, wz + r_m), (back - motor, wz - r_m), (Y0 + B.WOOFER_INSET, wz - r_b)], closed=True,
                       facecolor='#ededed', edgecolor='#777', lw=0.8, zorder=3))
    ax.add_patch(Rectangle((back - motor, wz - r_m), motor, 2 * r_m, facecolor='#8c8c8c', edgecolor='#555', lw=0.8, zorder=3))
    term = woofer_terminals()
    for sign, (_, yt, zt) in term.items():
        ax.add_patch(Circle((yt, zt), 4.0, facecolor=RED if sign == '+' else BLACK, edgecolor='white', lw=0.8, zorder=5.6))
    (_, yt, zp_), (_, _, zm_) = term['+'], term['-']
    ax.text(back + 6, zp_ - 2, 'the woofer\'s + terminal (red mark):\nat the bolt hole 22.5\u00b0 left of\nstraight '
            'down, seen from the front.\nThe red wire.', ha='left', va='top', fontsize=FS - 0.5, zorder=6, linespacing=1.15)
    ax.plot([back + 5, yt + 4], [zp_ - 4, zp_], color='#555', lw=0.6, zorder=5.8)
    ax.text(back + 6, zm_ - 8, 'its - terminal, opposite: at the\nbolt hole 22.5\u00b0 right of straight\nup. '
            'The black wire, under the\ntop beside the cable guide.', ha='left', va='top', fontsize=FS - 0.5, zorder=6, linespacing=1.15)
    ax.plot([back + 5, yt + 4], [zm_ - 10, zm_], color='#555', lw=0.6, zorder=5.8)
    ax.text(back - motor / 2, wz, 'woofer', ha='center', va='center', fontsize=FS - 0.5, color='white', rotation=90, zorder=4)
    # Rw's plate on the baffle, on its spacers, Rw on it
    (_, hy0, hz0), (_, hy1, hz1) = B.heat_sink_box()
    ax.add_patch(Rectangle((hy0, hz0), hy1 - hy0, hz1 - hz0, facecolor='#9aa7b4', edgecolor='#555', lw=0.6, zorder=3))
    for z in (hz0 + 10, hz1 - 10):
        ax.add_patch(Rectangle((yi0, z - 3), hy0 - yi0, 6, facecolor='#c9c9c9', edgecolor='#666', lw=0.5, zorder=3))
    (_, ry0, rz0), (_, ry1, rz1) = B.rw_box()
    ax.add_patch(Rectangle((ry0, rz0), ry1 - ry0, rz1 - rz0, facecolor='#55606b', edgecolor='#333', lw=0.6, zorder=3.5))
    ax.text((ry0 + ry1) / 2, (rz0 + rz1) / 2, 'Rw', ha='center', va='center', fontsize=FS - 1, color='white', fontweight='bold',
            rotation=90, zorder=4)
    # the board on its feet, the room its parts take
    bb = B.board_box()
    ax.add_patch(Rectangle((bb['y0'], bb['z_under']), bb['y1'] - bb['y0'], bb['z_face'] - bb['z_under'], facecolor=BOARD_FC,
                           edgecolor=BOARD_EC, lw=1.0, zorder=3))
    ax.add_patch(Rectangle((bb['y0'], bb['z_face']), bb['y1'] - bb['y0'], bb['z_parts'] - bb['z_face'], facecolor='none',
                           edgecolor='#777', lw=0.7, ls=':', zorder=3))
    ax.text((bb['y0'] + bb['y1']) / 2, (bb['z_face'] + bb['z_parts']) / 2, 'the board, face up on its six feet\n'
            '(its parts up to %g mm)' % B.BOARD['parts_h'], ha='center', va='center', fontsize=FS - 0.5, color='#444', zorder=4)
    od, g = B.FOOT['tube_od'], B.GROMMET
    for y, on in sorted({(round(fy, 3), on) for _, fy, on in B.board_feet()}):
        tube = B.board_foot_tube(on)
        ax.add_patch(Rectangle((y - od / 2, bb['z_under'] - tube), od, tube, facecolor=BOARD_FC, edgecolor=BOARD_EC, lw=0.6,
                               zorder=3))
        ax.add_patch(Rectangle((y - g['od'] / 2, bb['z_under'] - tube - g['groove'] - g['lower']), g['od'],
                               g['groove'] + g['lower'], facecolor='#262626', edgecolor='none', zorder=3))
    # the posts on the back: the black one nearer (seen from the right), the red one behind it
    zp = next(h.z for h in B.holes() if h.what == 'binding post')
    ax.plot([Y0 + D - B.POST_STUD, Y0 + D + 13], [zp, zp], color='#555', lw=2.6, solid_capstyle='butt', zorder=4)
    ax.add_patch(Rectangle((Y0 + D + 2, zp - 6), 11, 12, facecolor=BLACK, edgecolor='#333', lw=0.6, zorder=4.5))
    ax.text(Y0 + D + 20, zp - 8, 'the binding posts: the black (-)\none here, the red (+) one behind it',
            ha='left', va='bottom', fontsize=FS - 0.5, rotation=90, zorder=6)
    # the top's cable hole, its two guides, the head above
    cy = next(h.y for h in B.holes() if h.panel == 'top' and h.what.startswith('cable hole'))
    ax.add_patch(Rectangle((cy - 6, ZT - T - 0.4), 12, T + 0.8, facecolor='white', edgecolor='none', zorder=2.2))
    for z0 in (ZT, ZT - T - 10):
        ax.add_patch(Rectangle((cy - 18, z0), 36, 10, facecolor='#8fb6d6', edgecolor='#4a7396', lw=0.6, zorder=3))
    ax.text(cy - 22, ZT - T - 14, 'the cords out through the top\'s\ncable hole, into the head', ha='right', va='top',
            fontsize=FS - 0.5, zorder=6)
    ax.text(cy, ZT + 16, 'the head', ha='center', va='bottom', fontsize=FS - 0.5, color='#555')
    # the runs: each wire as modelled (wire_runs), seen from the side; the bundle up the back wall spread out to be seen, the
    # woofer's pair drawn just off the brace, the baffle and the top it is tied to
    top_u, yb, z_top = B.braces()[0][1], yi0, ZT - T
    nudge = lambda y, z: (y + 2.4 if abs(y - yb) < 1e-6 else y, z + 2.4 if abs(z - top_u) < 1e-6 else
                          z - 2.4 if abs(z - z_top) < 1e-6 else z)
    for key in RUN_KEYS:
        for lab, pts in runs[key]:
            if key == 'coax_cords' and lab.endswith('-'):          # a cord's two conductors: drawn as one cord
                continue
            off = BUNDLE.get(lab, 0.0)
            yz = [nudge(p[1] + (off if abs(p[1] - wy) < 1e-6 and 0 < i < len(pts) - 1 else 0.0), p[2])
                  for i, p in enumerate(pts)]
            wire_line(ax, yz, RUN_COL[lab], lw=2.6 if key == 'coax_cords' else 1.8,
                      z=5.2 if lab in ('IN+', 'WOOF+') else 5.0)
    # the legend of the runs, in the empty middle compartment
    braces = B.braces()
    y_l, z_l = yi0 + 8, max(b for _, _, b in braces) - 14         # under the upper brace
    ax.text(y_l, z_l, 'THE WIRES THAT LEAVE THE BOARD', fontsize=FS, fontweight='bold', va='top', zorder=6)
    z_l -= 16
    legend = [((RED, BLACK), 'IN+ / IN-: from the posts, %.2f m each' % lengths['post_pair']),
              ((GREY,), 'RW, RW: to Rw on its plate, %.2f m each' % lengths['rw_pair']),
              ((RED, BLACK), 'WOOF+ / WOOF-: up the back wall through\nboth braces\' Ø16 hole; the red one along\n'
                             'the upper brace and up the baffle to the\nwoofer\'s + terminal, the black one on up,\n'
                             'under the top and down the baffle to its\n- terminal; tied down to %g mm short\n'
                             'of each terminal, the rest a service loop;\nred %.2f m, black %.2f m' % (
                                 WOOFER_TIES_STOP, wire_cuts_m()['WOOF+'], wire_cuts_m()['WOOF-'])),
              ((CORD,), 'the W and T cords: the same way up, out\nthrough the top\'s cable hole into the\n'
                        'head, %.2f m each in the box' % lengths['coax_cords'])]
    for cols, txt in legend:
        for k, c in enumerate(cols):
            ax.plot([y_l + 2, y_l + 22], [z_l - 4 - 3.5 * k] * 2, color=c, lw=2.2, zorder=6)
        ax.text(y_l + 28, z_l, txt, fontsize=FS - 0.5, va='top', zorder=6, linespacing=1.2)
        z_l -= 12 + 11 * txt.count('\n') + 6
    ax.set_xlim(Y0 - 25, Y0 + D + 42)
    ax.set_ylim(ZB - 12, ZT + 40)
    ax.set_aspect('equal')
    ax.set_anchor('N')
    ax.axis('off')
    ax.set_title('1. SIDE SECTION through the middle, seen from the right\n(the front on the left)', fontsize=FS + 2, loc='left',
                 fontweight='bold')


def panel_plan(ax, runs, lengths):
    """2. the bottom compartment from above, the front at the bottom"""
    Y0, D, T, TB, hw = B.Y0, B.D, B.T, B.TB, B.W / 2
    yi0, yi1 = Y0 + TB, Y0 + D - T
    mdf = dict(facecolor=MDF_FC, edgecolor=MDF_EC, lw=0.8, zorder=2)
    for xy, ww, hh in (((-hw, Y0), T, D), ((hw - T, Y0), T, D), ((-hw + T, Y0), 2 * hw - 2 * T, TB), ((-hw + T, yi1), 2 * hw - 2 * T, T)):
        ax.add_patch(Rectangle(xy, ww, hh, **mdf))
    ax.add_patch(Rectangle((-hw + T, yi0), 2 * hw - 2 * T, yi1 - yi0, facecolor='#f4f1ea', edgecolor='none', zorder=1))
    cb = B.CORNER_BLOCK['size']
    for x, y in B.corner_blocks_xy():
        ax.add_patch(Rectangle((x - cb / 2, y - cb / 2), cb, cb, facecolor='none', edgecolor=MDF_EC, lw=0.7, ls='--', zorder=2))
    bb = B.board_box()
    ax.add_patch(Rectangle((bb['x0'], bb['y0']), bb['x1'] - bb['x0'], bb['y1'] - bb['y0'], facecolor=BOARD_FC, edgecolor=BOARD_EC,
                           lw=1.0, zorder=3))
    for p in D_X['parts']:
        for rings in p['footprint']:
            ax.add_patch(MPoly([(bb['x0'] + u, bb['y0'] + v) for u, v in rings[0]], closed=True, facecolor='#c4bfb3',
                               edgecolor='#9a958a', lw=0.5, zorder=3.1))
        cu, cv = p['centre']
        ax.text(bb['x0'] + cu, bb['y0'] + cv, p['id'], ha='center', va='center', fontsize=FS - 2.5, color='#555', zorder=3.2)
    for (fx, fy, on) in B.board_feet():
        ax.add_patch(Circle((fx, fy), B.FOOT['tube_od'] / 2, facecolor='none', edgecolor='#2e7d32', lw=0.9,
                            ls='--' if on == 'block' else '-', zorder=3.3))
    # Rw's plate on the baffle (edge-on from above), its spacers, Rw on it with its tags at its ends
    (hx0, hy0, _), (hx1, hy1, _) = B.heat_sink_box()
    ax.add_patch(Rectangle((hx0, hy0), hx1 - hx0, hy1 - hy0, facecolor='#9aa7b4', edgecolor='#555', lw=0.6, zorder=3))
    for x in (hx0 + 10, hx1 - 10):
        ax.add_patch(Rectangle((x - 3, yi0), 6, hy0 - yi0, facecolor='#c9c9c9', edgecolor='#666', lw=0.5, zorder=3))
    (rx0, ry0, _), (rx1, ry1, _) = B.rw_box()
    ax.add_patch(Rectangle((rx0, ry0), rx1 - rx0, ry1 - ry0, facecolor='#55606b', edgecolor='#333', lw=0.6, zorder=3.5))
    ax.text((rx0 + rx1) / 2, (ry0 + ry1) / 2, 'Rw', ha='center', va='center', fontsize=FS - 1, color='white', fontweight='bold',
            zorder=4)
    for x in (rx0, rx1):
        ax.add_patch(Rectangle((x - 2.5 if x < 0 else x - 0.5, (ry0 + ry1) / 2 - 2.5), 3, 5, facecolor='#c0c4c8',
                               edgecolor='#333', lw=0.5, zorder=4))
    # the posts on the back wall, their studs through it; the braces' wire hole above
    posts = sorted((h for h in B.holes() if h.what == 'binding post'), key=lambda h: h.x)
    for h_, col, s_ in zip(posts, (RED, BLACK), ('+', '-')):
        ax.plot([h_.x, h_.x], [h_.y - B.POST_STUD, h_.y + 6], color='#555', lw=2.4, solid_capstyle='butt', zorder=4)
        ax.add_patch(Circle((h_.x, h_.y + 9), 6.5, facecolor=col, edgecolor='#333', lw=0.7, zorder=4.5))
        ax.text(h_.x, h_.y + 9, s_, color='white', ha='center', va='center', fontsize=FS, fontweight='bold', zorder=5)
    wx, wy = B.wire_hole_xy()
    ax.add_patch(Circle((wx, wy), B.WIRE_HOLE_D / 2, facecolor='none', edgecolor='#333', lw=0.9, ls='--', zorder=5.5))
    # the runs from above: the post pair to the studs, the RW pair to Rw, the rest to the wire hole and up
    for key in ('woofer_pair', 'coax_cords', 'rw_pair', 'post_pair'):
        for lab, pts in runs[key]:
            if key == 'post_pair' and lab == 'IN-':
                continue
            xy = [(p[0], p[1]) for p in pts[:2]]
            wire_line(ax, xy, RUN_COL[lab], lw=1.0 if key == 'coax_cords' else 1.6, z=5.0)
    for lab, pts in runs['post_pair']:                           # the red wire last: over the black where they cross
        if lab == 'IN-':
            wire_line(ax, [(p[0], p[1]) for p in pts], BLACK, lw=1.6, z=4.9)
    for w_ in D_X['wires']:
        lab, u, v = w_['label'], w_['u'], w_['v']
        ax.add_patch(Circle((bb['x0'] + u, bb['y0'] + v), LAY['wire_d'] / 2, facecolor='#333', edgecolor='none', zorder=5.6))
        back = v > D_X['h'] / 2
        ax.text(bb['x0'] + u, bb['y0'] + v + (-4.0 if back else 4.0), lab, rotation=90, ha='center', va='top' if back else 'bottom',
                fontsize=FS - 2.5, fontweight='bold', zorder=6)
    note = dict(fontsize=FS - 1, va='center', zorder=6, linespacing=1.2)
    lead = dict(color='#555', lw=0.6, zorder=5.8)
    _, crosses = crossing_pair(D_X)
    x_l, x_r = -hw - 6, hw + 6
    t = ('the posts: red (+) on the LEFT, seen from the front. IN- is left of IN+ on the board, so the pair crosses once, in '
         'the air. %.2f m each' % lengths['post_pair']) if crosses else 'the posts: red (+) on the left. %.2f m each' % lengths['post_pair']
    ax.text(x_l, yi1 - 10, textwrap.fill(t, 21), ha='right', **note)
    ax.plot([x_l + 1, posts[0].x - 7], [yi1 - 10, posts[0].y + 9], **lead)
    ax.text(x_r, wy - 2, textwrap.fill('WOOF+ / WOOF- and the W and T cords: to the braces\' Ø16 hole (dashed), then up the '
                                       'back wall', 21), ha='left', **note)
    ax.plot([x_r - 1, wx + B.WIRE_HOLE_D / 2], [wy - 2, wy], **lead)
    ax.text(x_l, (bb['y0'] + bb['y1']) / 2 - 30, textwrap.fill('the board, face up on six feet (green): four on the corner '
                                                              'blocks (dashed), two on the floor', 21), ha='right', **note)
    ax.text(x_r, yi0 + 40, textwrap.fill('Rw on its plate on the baffle: the RW pair to its two tags, either way round. '
                                         '%.2f m each' % lengths['rw_pair'], 21), ha='left', **note)
    ax.plot([x_r - 1, rx1 + 3], [yi0 + 40, (ry0 + ry1) / 2], **lead)
    ax.text(0, Y0 - 6, 'FRONT (the baffle)', ha='center', va='top', fontsize=FS - 0.5, color='#555')
    ax.text(0, Y0 + D + 25, 'BACK', ha='center', va='bottom', fontsize=FS - 0.5, color='#555')
    ax.set_xlim(-hw - 84, hw + 84)
    ax.set_ylim(Y0 - 22, Y0 + D + 36)
    ax.set_aspect('equal')
    ax.set_anchor('N')
    ax.axis('off')
    ax.set_title('2. THE BOTTOM COMPARTMENT FROM ABOVE (the front at the bottom)', fontsize=FS + 2, loc='left', fontweight='bold')


def panel_outside(ax):
    """3. outside, from behind: the amplifier's cable to the posts"""
    wb, hb = B.W, 230.0
    ax.add_patch(Rectangle((0, 0), wb, hb, facecolor='#e9e4da', edgecolor=BOARD_EC, lw=1.4))
    ax.text(wb / 2, hb - 12, 'the back panel, from behind\n(its lower part)', ha='center', va='top', fontsize=FS)
    xr, xb = wb / 2 + B.POST_SPACING / 2, wb / 2 - B.POST_SPACING / 2       # seen from behind: red on the right
    zp = B.POST_FROM_BOTTOM
    ax.add_patch(FancyBboxPatch((330, 15), 170, 85, boxstyle='round,pad=3', facecolor='#3a3f45', edgecolor=BLACK, lw=1.2))
    ax.text(415, 55, 'AMPLIFIER\nthis speaker\'s channel', color='white', ha='center', va='center', fontsize=FS + 0.5,
            fontweight='bold')
    for x_amp, x_post, col, s_, z_turn in ((365, xr, RED, '+', 140), (465, xb, BLACK, '-', 168)):
        ax.plot([x_amp, x_amp, x_post, x_post], [100, z_turn, z_turn, zp], color=col, lw=3.0, zorder=2)
        ax.add_patch(Circle((x_amp, 100), 9, facecolor=col, edgecolor='white', lw=1.0, zorder=4))
        ax.text(x_amp, 100, s_, color='white', ha='center', va='center', fontsize=FS + 3, fontweight='bold', zorder=5)
        ax.add_patch(Circle((x_post, zp), 8, facecolor=col, edgecolor='#333', lw=1.0, zorder=3))
        ax.text(x_post, zp, s_, color='white', ha='center', va='center', fontsize=FS + 3, fontweight='bold', zorder=4)
    ax.text(wb / 2, zp - 14, 'binding posts, %g mm up:\nred (+) on the RIGHT, seen from behind' % LAY['post_from_bottom'],
            ha='center', va='top', fontsize=FS, fontweight='bold')
    ax.text(330, 0, 'speaker cable: amplifier + (red) to the red post,\namplifier - (black) to the black post', fontsize=FS,
            va='top')
    ax.set_xlim(-10, 515)
    ax.set_ylim(-40, hb + 10)
    ax.set_aspect('equal')
    ax.set_anchor('N')
    ax.axis('off')
    ax.set_title('3. OUTSIDE, from behind: where the amplifier\'s cable comes in', fontsize=FS + 2, loc='left', fontweight='bold')


def panel_rules(ax):
    ax.axis('off')
    line = lambda fs: fs * 1.3 / 72.0 / (ax.get_position().height * ax.figure.get_figheight())
    y = 1.0
    ax.text(0, y, '4. THE WIRES, AND THE RULES', fontsize=FS + 2.5, fontweight='bold', va='top', transform=ax.transAxes)
    y -= 0.035
    for _, title, text, length in run_rows():
        ax.text(0, y, '%s: %s' % (title, length), fontsize=FS + 0.8, fontweight='bold', va='top', transform=ax.transAxes)
        y -= line(FS + 0.8)
        rows = textwrap.wrap(text, 62)
        ax.text(0.03, y, '\n'.join(rows), fontsize=FS + 0.3, va='top', transform=ax.transAxes, linespacing=1.3)
        y -= line(FS + 0.3) * len(rows) + 0.012
    ax.text(0, y, 'Each length: the wire as drawn in 1 and 2 (the run\'s longest\nwhere they are cut alike), + 0.1 m, rounded up to '
            '0.05 m.', fontsize=FS,
            va='top', style='italic', transform=ax.transAxes, linespacing=1.3)
    y -= 2 * line(FS) + 0.02
    rules = [
        ('Red is +, black is -, all the way from the amplifier:', 'b'),
        ('  amplifier + > red post > the red wire > IN+ on the board', ''),
        ('  amplifier - > black post > the black wire > IN- on the board', ''),
        ('', ''),
        ('The coax: two flat twin cords, W (cone) and T (tweeter):', 'b'),
        ('  W+ / W- > the coax\'s cone terminals, + / -', ''),
        ('  T+ / T- > the coax\'s tweeter terminals, + / -', ''),
        ('  The conductor with the stripe or rib (or the red one) is the', ''),
        ('  + one, at both ends: wire each cord plainly, + to +, - to -.', ''),
        ('  The coax\'s reversed polarity is made ON THE BOARD (its hot', ''),
        ('  joints go to the W- and T- holes). Do not "correct" it.', ''),
        ('', ''),
        ('Finding a driver\'s + terminal:', 'b'),
        ('  marked + or red. If unmarked: touch a 1.5 V battery to the', ''),
        ('  woofer\'s (or the coax cone\'s) terminals for a moment; when', ''),
        ('  the cone moves OUT, the battery\'s + is on the + terminal.', ''),
        ('  Never on the tweeter.', ''),
        ('', ''),
        ('The crossover parts themselves have no polarity.', 'b'),
        ('', ''),
        ('Check with a multimeter before any driver is connected:', 'b'),
        ('  docs/box-build.md, section 10.1, gives the readings.', ''),
        ('', ''),
        ('The board in detail: sheet B10.', ''),
    ]
    for txt, style in rules:
        ax.text(0, y, txt, fontsize=FS + 0.8, fontweight='bold' if style else 'normal', va='top', transform=ax.transAxes)
        y -= line(FS + 0.8) if txt else line(FS + 0.8) * 0.5


def overview(path):
    runs, lengths = wire_runs(), wire_lengths_m()
    fig = plt.figure(figsize=(16.5, 11.7))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.0, 1.22, 0.95], height_ratios=[1.55, 1.0], wspace=0.08, hspace=0.1,
                          left=0.012, right=0.99, top=0.915, bottom=0.015)
    fig.suptitle('The crossover\'s wiring, from the amplifier to the drivers (one speaker; the other is the same).',
                 fontsize=FS + 5, fontweight='bold', x=0.012, y=0.975, ha='left')
    panel_section(fig.add_subplot(gs[:, 0]), runs, lengths)
    panel_plan(fig.add_subplot(gs[0, 1]), runs, lengths)
    panel_outside(fig.add_subplot(gs[1, 1]))
    panel_rules(fig.add_subplot(gs[:, 2]))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    sheet_board(os.path.join(OUT, 'B10_wiring_board.png'))
    overview(os.path.join(OUT, 'B11_wiring_overview.png'))
    with open(os.path.join(HERE, 'wire_runs.json'), 'w', encoding='utf-8', newline='\n') as fh:      # for build_box.py: Blender has no matplotlib
        json.dump({k: [(lab, [[round(float(c), 2) for c in p] for p in pts]) for lab, pts in v] for k, v in wire_runs().items()}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
