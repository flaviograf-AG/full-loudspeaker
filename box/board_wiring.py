"""board_wiring.py - the wiring sheets of the crossover, for a first-time builder: each printed board seen from its parts
side and from its solder side (turned over), every solder joint coloured and named, every wire's origin or destination
at its hole; and an overview of the speaker's wiring, from the amplifier's cable to the drivers.

Owner (2026-12-25): "make evident (like for dummies) how things should be connected/welded, from where, and with which
polarity in each part, making evident too where is the amplifier cable coming".

Reads box/board_layout.json (board_layout.py: the parts, holes, joints and their runs under the boards) and box_layout.py
(where the boards, posts, braces, plate and drivers sit). Writes box/drawings/B10_wiring_W.png, B11_wiring_C.png and
B12_wiring_overview.png. Each joint's colour comes with it from board_layout.json (red and black for the amplifier's + and
- sides, the default categorical palette's slots in fixed order for the rest); each joint is also named on the sheet, so
nothing rests on colour alone. Every number in the text (the stand-off, the depth allowed under a board, the resistors'
raise, the posts' height, the wire lengths) comes from the same file.

Prior art checked: WireViz (harness diagrams; needs Graphviz, and draws connectors and cables, not parts on a plate),
schemdraw (schematics, which is not what was asked), Fritzing (hand-drawn, no data input). Matplotlib, as the board
drawing B09 (board_layout.draw), drawing from the same data as the print.
"""
import json
import math
import os
import sys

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

_KIND_COL = {j['kind']: j['colour'] for d in LAY['boards'].values() for j in d['joints']}
RED, BLACK, GREY = _KIND_COL['plus'], _KIND_COL['gnd'], '#8a8a8a'
BOARD_FC, BOARD_EC, MARK_C = '#dcd9d2', '#4d4d4d', '#b9b5ac'
COPPER, COPPER_D, IRON, BOBBIN = '#c77a3d', '#9c5a2a', '#6b6f75', '#2b2b2b'
CAP_COL = {'bipolar': ('#2f3d4f', 'white'), 'film': ('#e3c35a', BLACK)}          # telling types apart, not the real colours
RES_FC = '#f4f2ec'
FS = 8.0

# where each wire that leaves a board goes or comes from; the coax's twin cords: the conductor with the stripe or rib
# (or the red one) lands on the + terminal
HOLE_TEXT = {      # label: (the wire, where it goes or comes from, its colour, the short tag over its hole)
    'IN+': ('red wire', 'from the red (+) post', RED, 'from the red post (+)'),
    'IN-': ('black wire', 'from the black (-) post', BLACK, 'from the black post (-)'),
    'WOOF+': ('red wire', 'to the woofer\'s + terminal', RED, 'to the woofer + (red)'),
    'WOOF-': ('black wire', 'to the woofer\'s - terminal', BLACK, 'to the woofer - (black)'),
    'RZ': ('wire', 'to Rz on the aluminium plate, either tag', GREY, 'to Rz'),
    'W+': ('W cord, marked conductor', 'to the coax\'s W (cone) + terminal', '#7a4b2a', 'to the coax W+ (marked)'),
    'W-': ('W cord, plain conductor', 'to the coax\'s W (cone) - terminal', '#7a4b2a', 'to the coax W- (plain)'),
    'T+': ('T cord, marked conductor', 'to the coax\'s T (tweeter) + terminal', '#7a4b2a', 'to the coax T+ (marked)'),
    'T-': ('T cord, plain conductor', 'to the coax\'s T (tweeter) - terminal', '#7a4b2a', 'to the coax T- (plain)'),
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
    """the part as it looks from above the board (from the baffle), roughly to scale; its leads to its lead holes"""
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


def panel_parts(ax, b, d):
    w, h = d['w'], d['h']
    ax.add_patch(Rectangle((0, 0), w, h, facecolor=BOARD_FC, edgecolor=BOARD_EC, lw=1.4, zorder=1))
    for p in d['parts']:
        fill(ax, p['groove'], MARK_C, z=2)
    for m in d['marks']:
        fill(ax, m['poly'], '#8f8a7f', z=2)
    for f in d['feet']:                                           # the screw through each foot, from this side
        ax.add_patch(Circle(f, 4.0, facecolor='#9aa0a6', edgecolor='#555', lw=0.8, zorder=3))
        ax.plot([f[0] - 2.2, f[0] + 2.2], [f[1], f[1]], color='#444', lw=0.9, zorder=3.1)
        ax.plot([f[0], f[0]], [f[1] - 2.2, f[1] + 2.2], color='#444', lw=0.9, zorder=3.1)
    for p in d['parts']:
        draw_part(ax, p)
    # the wires: through their holes, from the board's top edge
    for wv in d['wires']:
        lab = wv['label']
        what, where, col, tag = HOLE_TEXT[lab]
        ax.add_patch(Circle((wv['u'], wv['v']), LAY['wire_d'] / 2, facecolor='#333', edgecolor='none', zorder=3))
        ax.plot([wv['u'], wv['u']], [wv['v'], h + 9], color=col, lw=3.2, zorder=4, solid_capstyle='round',
                path_effects=[pe.Stroke(linewidth=4.6, foreground='white'), pe.Normal()])
        ax.text(wv['u'], wv['v'] - 4.2, lab, ha='center', va='top', fontsize=FS - 1, fontweight='bold', zorder=6,
                color=BLACK, bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.85))
        ax.text(wv['u'] - 1.0, h + 10.5, tag, rotation=55, ha='left', va='bottom', fontsize=FS, color=BLACK, zorder=6,
                fontweight='bold')
    ax.set_xlim(-6, w + 70)
    ax.set_ylim(-8, h + 75)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('PARTS SIDE: board %s as it hangs on the back panel, seen from the front of the box (from inside, '
                 'looking at the back wall).\nEach part sits on its outline; the wires come through their holes from this side.'
                 % b, fontsize=FS + 1.5, loc='left', fontweight='bold')


# ------------------------------------------------------------------ the solder side
def panel_solder(ax, b, d):
    w, h = d['w'], d['h']
    cols = joint_colours(d)
    mx = lambda q: (w - q[0], q[1])                               # turned over left to right: u -> w - u
    ax.add_patch(Rectangle((0, 0), w, h, facecolor=BOARD_FC, edgecolor=BOARD_EC, lw=1.4, zorder=1))
    rim = LAY['rim']['w']
    ax.add_patch(Rectangle((0, 0), w, h, facecolor='none', edgecolor='#a8a39a', lw=rim * 2.2, zorder=1.2))
    for f in d['feet']:
        c = mx(f)
        ax.add_patch(Circle(c, LAY['foot']['tube_od'] / 2, facecolor='#c9c5bc', edgecolor='#555', lw=0.9, zorder=3))
        ax.add_patch(Circle(c, LAY['grommet']['od'] / 2, facecolor='#262626', edgecolor='none', zorder=3.1))
        ax.text(c[0], c[1] - 8.2, 'foot', ha='center', va='top', fontsize=FS - 2, color='#555', zorder=3)
    # runs: each joint's bent leads and wire offcuts, with a white edge so that a crossing shows which passes over
    for j in d['joints']:
        for run in j['runs']:
            xs, ys = zip(*[mx(q) for q in run])
            ax.plot(xs, ys, color=cols[j['name']], lw=3.0, zorder=4, solid_capstyle='round', solid_joinstyle='round',
                    path_effects=[pe.Stroke(linewidth=5.2, foreground='white'), pe.Normal()])
    # where each joint is soldered: every lead and wire hole of it
    for j in d['joints']:
        for pt in j['points']:
            c = mx((pt['u'], pt['v']))
            hole = pt['what'].endswith('hole')
            ax.add_patch(Circle(c, 2.6 if hole else 2.0, facecolor='#d7dadd', edgecolor=cols[j['name']], lw=1.4, zorder=5))
            if not hole:
                ax.text(c[0] + 2.6, c[1] + 2.4, pt['what'], fontsize=FS - 2, color=BLACK, zorder=6, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.08', fc='white', ec='none', alpha=0.8))
        for t in j['taps']:                                       # a run soldered onto another run of its joint
            ax.add_patch(Circle(mx(t), 1.9, facecolor=cols[j['name']], edgecolor='white', lw=1.0, zorder=5))
    # the joint names, where board_layout.label_spots put them
    for j in d['joints']:
        m = mx(j['label_at'])
        ax.text(m[0], m[1], j['name'], ha='center', va='center', fontsize=FS - 0.5, fontweight='bold', zorder=7,
                color=BLACK, bbox=dict(boxstyle='round,pad=0.25', fc='white', ec=cols[j['name']], lw=1.6))
    for x in d['crossings']:
        c = mx((x['u'], x['v']))
        ax.add_patch(Circle(c, 4.2, facecolor='none', edgecolor='#555', lw=0.9, ls=(0, (2, 1.5)), zorder=7))
    # the wires through their holes, off the edge
    for wv in d['wires']:
        lab = wv['label']
        what, where, col, tag = HOLE_TEXT[lab]
        c = mx((wv['u'], wv['v']))
        ax.plot([c[0], c[0]], [c[1], h + 9], color=col, lw=3.2, zorder=4.5, solid_capstyle='round',
                path_effects=[pe.Stroke(linewidth=4.6, foreground='white'), pe.Normal()])
        ax.text(c[0], c[1] - 4.2, lab, ha='center', va='top', fontsize=FS - 1, fontweight='bold', zorder=6,
                bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.85))
    ax.set_xlim(-6, w + 70)
    ax.set_ylim(-8, h + 22)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('SOLDER SIDE: the same board turned over, left to right (what was on the left is now on the right).\n'
                 'Each coloured line is one joint: bend the sleeved leads along it, or bridge with insulated solid wire, and '
                 'solder at every dot.',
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


def panel_notes(ax, b, d):
    ax.axis('off')
    cols = joint_colours(d)
    y = 1.0
    ax.text(0, y, 'THE JOINTS OF BOARD %s' % b, fontsize=FS + 2, fontweight='bold', va='top', transform=ax.transAxes)
    y -= 0.045
    for j in d['joints']:
        ax.add_patch(Rectangle((0.0, y - 0.022), 0.06, 0.018, color=cols[j['name']], transform=ax.transAxes))
        ax.text(0.08, y, j['name'], fontsize=FS + 0.5, fontweight='bold', va='top', transform=ax.transAxes)
        txt = joint_text(j)
        lines, line = [], ''
        for word in txt.split(' '):
            if len(line) + len(word) > 52:
                lines.append(line)
                line = word
            else:
                line = (line + ' ' + word).strip()
        lines.append(line)
        ax.text(0.08, y - 0.022, '\n'.join(lines), fontsize=FS - 0.3, va='top', transform=ax.transAxes, linespacing=1.25)
        y -= 0.03 + 0.021 * len(lines)
    y -= 0.015
    notes = [
        'SOLDER, don\'t weld: a 60 W iron or more for the thick coil wire.',
        'NO PART ON THIS BOARD HAS A POLARITY. Coils, resistors and these',
        'capacitors (Jantzen ECap are bipolar, Cross Caps are film) go either',
        'way round. Only the wires have a polarity: red = the amplifier\'s +,',
        'black = its -, and each driver\'s + terminal as named at its hole.',
        'Push each lead through its hole, slide heat-shrink over it, bend it',
        'along its line on the solder side and solder. Where a lead does not',
        'reach, bridge with insulated solid wire, stripped at its ends only.',
        'EVERY RUN IS INSULATED; only the solder points are bare. A dot on a',
        'line: solder the end of that run onto the line there (strip 5 mm).',
        'Keep everything under the board within %g mm of it: the back panel' % LAY['under_max'],
        'is %.1f mm away. Runs of different joints keep their sleeves apart.' % LAY['foot']['standoff'],
        'Where two lines cross (dashed rings), one passes over the other in',
        'its sleeve: nothing is soldered there, nothing bare may touch.',
    ]
    if b == 'C':
        notes += ['THE COAX IS WIRED REVERSED ON PURPOSE: its sections\' hot sides',
                  '(M3, T3) go to its - terminals (holes W-, T-). The crossover was',
                  'designed that way; "correcting" it cancels the sound near 220 Hz.']
    else:
        notes += ['Rz (50 W) is not on the board: it sits on the aluminium plate on',
                  'the right side wall. Its two wires come back to the RZ holes.']
    ax.text(0, y, '\n'.join(notes), fontsize=FS, va='top', transform=ax.transAxes, linespacing=1.35)


def sheet(b, path):
    d = LAY['boards'][b]
    fig = plt.figure(figsize=(16.5, 11.7))
    gs = fig.add_gridspec(2, 2, width_ratios=[2.25, 1.0], height_ratios=[1.32, 1.0], wspace=0.04, hspace=0.12,
                          left=0.02, right=0.985, top=0.93, bottom=0.02)
    fig.suptitle('Crossover board %s (%s): wiring. Every value and joint from box/board_layout.json, as printed.' %
                 (b, d['title'].lower()), fontsize=FS + 5, fontweight='bold', x=0.02, ha='left')
    panel_parts(fig.add_subplot(gs[0, 0]), b, d)
    panel_solder(fig.add_subplot(gs[1, 0]), b, d)
    panel_notes(fig.add_subplot(gs[:, 1]), b, d)
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ------------------------------------------------------------------ the whole speaker
def overview(path):
    T = B.T
    IW, IH = B.IW, B.H - 2 * T
    vin = lambda z_head: z_head - (B.ZB + T)                    # head z -> height above the inner floor
    fig = plt.figure(figsize=(16.5, 11.7))
    gs = fig.add_gridspec(1, 3, width_ratios=[0.9, 1.45, 0.95], wspace=0.04, left=0.02, right=0.985, top=0.93, bottom=0.02)
    fig.suptitle('The crossover\'s wiring, from the amplifier to the drivers (one speaker; the other is the same).',
                 fontsize=FS + 5, fontweight='bold', x=0.02, ha='left')
    lab = dict(fontsize=FS, va='center', zorder=6)
    lead = dict(color='#555', lw=0.7, zorder=5.5)

    # --- 1. outside, from behind: the amplifier's cable to the posts
    ax = fig.add_subplot(gs[0, 0])
    ax.set_title('1. OUTSIDE, seen from behind the speaker', fontsize=FS + 2, loc='left', fontweight='bold')
    Wb, Hb = B.W, B.H
    ax.add_patch(Rectangle((0, 0), Wb, Hb, facecolor='#e9e4da', edgecolor=BOARD_EC, lw=1.4))
    ax.text(Wb / 2, Hb - 30, 'the back panel\n(the head is on top)', ha='center', va='top', fontsize=FS + 1)
    xr, xb = Wb / 2 + B.POST_SPACING / 2, Wb / 2 - B.POST_SPACING / 2          # seen from behind: red on the right
    zp = B.POST_FROM_BOTTOM
    ax.add_patch(FancyBboxPatch((40, -270), 180, 95, boxstyle='round,pad=3', facecolor='#3a3f45', edgecolor=BLACK, lw=1.2))
    ax.text(130, -195, 'AMPLIFIER\nthis speaker\'s channel', color='white', ha='center', va='top', fontsize=FS + 0.5,
            fontweight='bold')
    for x_amp, x_post, col, s_ in ((165, xr, RED, '+'), (95, xb, BLACK, '-')):
        ax.add_patch(Circle((x_amp, -175), 10, facecolor=col, edgecolor='white', lw=1.0, zorder=4))
        ax.text(x_amp, -175, s_, color='white', ha='center', va='center', fontsize=FS + 3, fontweight='bold', zorder=5)
        ax.plot([x_amp, x_amp, x_post, x_post], [-165, 55, 55 + (6 if s_ == '+' else 0), zp], color=col, lw=3.2, zorder=2)
        ax.add_patch(Circle((x_post, zp), 9, facecolor=col, edgecolor='#333', lw=1.0, zorder=3))
        ax.text(x_post, zp, s_, color='white', ha='center', va='center', fontsize=FS + 4, fontweight='bold', zorder=4)
    ax.text(Wb / 2, zp + 22, 'binding posts, %g mm up:\nred (+) on the RIGHT, seen from behind' % LAY['post_from_bottom'],
            ha='center', va='bottom',
            fontsize=FS + 0.5, fontweight='bold')
    ax.text(178, -60, 'speaker cable:\namplifier + (red) to the red post,\namplifier - (black) to the black post', fontsize=FS,
            va='center')
    ax.set_xlim(-10, Wb + 120)
    ax.set_ylim(-300, Hb + 20)
    ax.set_aspect('equal')
    ax.axis('off')

    # --- 2. inside, from the front with the baffle off
    ax = fig.add_subplot(gs[0, 1])
    ax.set_title('2. INSIDE, seen from the front with the baffle off, looking at the back wall\n'
                 '(seen from here the red post is on the LEFT)', fontsize=FS + 2, loc='left', fontweight='bold')
    ax.add_patch(Rectangle((0, 0), IW, IH, facecolor='#f1ede5', edgecolor=BOARD_EC, lw=1.4))
    ax.text(IW / 2, -12, 'floor', ha='center', fontsize=FS - 1, color='#555')
    xr_in, xb_in = (B.W / 2 - B.POST_SPACING / 2) - T, (B.W / 2 + B.POST_SPACING / 2) - T
    zp_in = B.POST_FROM_BOTTOM - T
    for name, top, bot in B.braces():
        ax.add_patch(Rectangle((0, vin(bot)), IW, vin(top) - vin(bot), facecolor='#cbbfa8', edgecolor='#7d6f57', lw=0.8))
        ax.add_patch(Circle((IW / 2, (vin(top) + vin(bot)) / 2), B.WIRE_HOLE_D / 2, facecolor='white', edgecolor='#333',
                            lw=0.8, zorder=3))
        ax.text(IW + 8, (vin(top) + vin(bot)) / 2, '%s brace: the four post wires\nup through its Ø10 hole' % name, **lab)
    hole_xy = {}
    for b, d in LAY['boards'].items():
        x0, v0 = (IW - d['w']) / 2, d['bottom_from_bottom'] - T
        ax.add_patch(Rectangle((x0, v0), d['w'], d['h'], facecolor=BOARD_FC, edgecolor=BOARD_EC, lw=1.2, zorder=2))
        ax.text(x0 + 4, v0 + 5, 'BOARD %s (%s)' % (b, d['title'].lower()), ha='left', va='bottom', fontsize=FS + 0.5,
                fontweight='bold', color='#555', zorder=3)
        for wv in d['wires']:
            q = (x0 + wv['u'], v0 + wv['v'])
            hole_xy.setdefault((b, wv['label']), []).append(q)
            ax.add_patch(Circle(q, 2.4, facecolor='#333', edgecolor='none', zorder=4))
            ax.text(q[0], q[1] - 4, wv['label'], ha='center', va='top', fontsize=FS - 2.5, fontweight='bold', zorder=5)
    for x, col in ((xr_in, RED), (xb_in, BLACK)):
        ax.add_patch(Circle((x, zp_in), 5, facecolor=col, edgecolor='#333', lw=0.8, zorder=4))
    ax.text(IW + 8, zp_in, 'the posts, from inside:\nred on the left', **lab)
    ax.plot([xb_in + 6, IW + 6], [zp_in, zp_in], **lead)
    # the four post wires: up the middle, through both braces, to each board's IN holes
    up = max(vin(r[1]) for r in B.braces()) + 4.0                # just above the upper brace
    v0w = LAY['boards']['W']['bottom_from_bottom'] - T
    for k, (b, sign, col) in enumerate((('W', '+', RED), ('W', '-', BLACK), ('C', '+', RED), ('C', '-', BLACK))):
        x_post = xr_in if sign == '+' else xb_in
        q = hole_xy[(b, 'IN' + sign)][0]
        xm = IW / 2 - 3 + 2 * k
        y_turn = zp_in + 18 + 4 * k
        if b == 'W':                                             # board W's: up the right wall, over the board's top edge
            xw, yt = IW - 1.5 - 2.0 * k, v0w + LAY['boards']['W']['h'] + 8.0 + 2.0 * k   # above the RZ wires
            route = [(x_post, zp_in), (x_post, y_turn), (xm, y_turn), (xm, up + 2 * k), (xw, up + 2 * k), (xw, yt),
                     (q[0], yt), (q[0], q[1])]
        else:                                                    # board C's: up the left wall, past board W
            xw, yt = 1.5 + 2.0 * (k - 2), q[1] + 9 + 2.0 * (k - 2)
            route = [(x_post, zp_in), (x_post, y_turn), (xm, y_turn), (xm, up + 2 * k), (xw, up + 2 * k), (xw, yt),
                     (q[0], yt), (q[0], q[1])]
        xs, ys = zip(*route)
        ax.plot(xs, ys, color=col, lw=1.8, zorder=3.5, solid_joinstyle='round')
    # the woofer (on the baffle, behind the viewer) and its two wires
    zw = vin(B.WOOFER_Z)
    ax.add_patch(Circle((IW / 2, zw), B.WOOFER_CUTOUT_D / 2, facecolor='none', edgecolor='#9a9a9a', lw=1.0, ls=(0, (1.5, 2.5)),
                        zorder=2.5))
    term = [(IW / 2 - 5, zw - B.WOOFER_CUTOUT_D / 2 + 12), (IW / 2 + 5, zw - B.WOOFER_CUTOUT_D / 2 + 12)]
    for (lab_, col), t in zip((('WOOF+', RED), ('WOOF-', BLACK)), term):
        q = hole_xy[('W', lab_)][0]
        ax.plot([q[0], q[0], t[0], t[0]], [q[1], q[1] + 6, q[1] + 6, t[1]], color=col, lw=1.8, zorder=3.6)
        ax.add_patch(Rectangle((t[0] - 2, t[1] - 3), 4, 6, facecolor=col, edgecolor='white', lw=0.5, zorder=4))
    ax.text(-8, zw + 60, 'woofer: on the FRONT wall,\nbehind you (dotted: its\ncut-out). Its terminals\npoint down: + red, - black',
            ha='right', **lab)
    ax.plot([-6, IW / 2 - B.WOOFER_CUTOUT_D / 2 * 0.72], [zw + 60, zw + B.WOOFER_CUTOUT_D / 2 * 0.69], **lead)
    ax.plot([-6, term[0][0] - 3], [zw - 60, term[0][1]], **lead)
    ax.text(-8, zw - 60, 'the woofer\'s terminals', ha='right', **lab)
    # the aluminium plate with Rz, on the right side wall
    hs = B.HEATSINK
    zc = vin(B.ZT - hs['centre_below_top'])
    xp = IW - hs['standoff'] - hs['t']
    ax.add_patch(Rectangle((xp, zc - hs['h'] / 2), hs['t'] + 1.5, hs['h'], facecolor='#b7bcc2', edgecolor='#555', lw=0.8,
                           zorder=3))
    for k, q in enumerate(hole_xy[('W', 'RZ')]):
        ax.plot([q[0], q[0], xp], [q[1], q[1] + 10 + 4 * k, q[1] + 10 + 4 * k], color=GREY, lw=1.8, zorder=3.6)
    ax.text(IW + 8, zc - 40, 'aluminium plate with Rz (50 W),\non the RIGHT side wall: its two\nwires to the RZ holes', **lab)
    ax.plot([xp + 4, IW + 6], [zc - 40, zc - 40], **lead)
    # the coax cords: up through the top's cable hole into the head
    ax.add_patch(Rectangle((IW / 2 - 6, IH - 2), 12, 8, facecolor='white', edgecolor='#333', lw=0.8, zorder=4))
    for cord, dx in (('W', -2.5), ('T', 2.5)):
        for k, pol in enumerate(('+', '-')):
            q = hole_xy[('C', cord + pol)][0]
            xe = IW / 2 + dx + (k - 0.5) * 1.6
            ax.plot([q[0], q[0], xe, xe], [q[1], IH - 9 - 2 * k, IH - 9 - 2 * k, IH + 4], color='#7a4b2a',
                    lw=1.7 if pol == '+' else 1.1, zorder=3.6)
    ax.text(IW / 2 + 12, IH + 14, 'the W and T cords (flat twin cord): up through the cable hole\nin the top, into the head, '
            'to the coax', va='bottom', fontsize=FS)
    ax.set_xlim(-120, IW + 150)
    ax.set_ylim(-25, IH + 45)
    ax.set_aspect('equal')
    ax.axis('off')

    # --- 3. the rules
    ax = fig.add_subplot(gs[0, 2])
    ax.axis('off')
    rules = [
        ('3. THE RULES', 'h'),
        ('Red is +, black is -, all the way from the amplifier:', 'b'),
        ('  amplifier + > red post > the two red wires > IN+ on each board', ''),
        ('  amplifier - > black post > the two black wires > IN- on each board', ''),
        ('  (%.1f m to board W, %.1f m to board C)' % (LAY['post_wire_m']['W'], LAY['post_wire_m']['C']), ''),
        ('', ''),
        ('Board W (woofer):', 'b'),
        ('  WOOF+ > the woofer\'s + terminal (red wire)', ''),
        ('  WOOF- > the woofer\'s - terminal (black wire)', ''),
        ('  RZ, RZ > the two tags of Rz, either way round', ''),
        ('', ''),
        ('Board C (coax), two flat twin cords, W (cone) and T (tweeter):', 'b'),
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
        ('Each board in detail: sheets B10 (board W), B11 (board C).', ''),
    ]
    y = 1.0
    for txt, style in rules:
        ax.text(0, y, txt, fontsize=FS + (2.5 if style == 'h' else 0.8), fontweight='bold' if style else 'normal', va='top',
                transform=ax.transAxes)
        y -= 0.032 if txt else 0.016
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    sheet('W', os.path.join(OUT, 'B10_wiring_W.png'))
    sheet('C', os.path.join(OUT, 'B11_wiring_C.png'))
    overview(os.path.join(OUT, 'B12_wiring_overview.png'))


if __name__ == '__main__':
    main()
