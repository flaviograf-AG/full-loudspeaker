"""box_drawings.py - dimensioned drawings of the MDF box, from box_layout.py (no Blender).

Writes box/drawings/B01_overview.png ... B08_cutting_plan.png (with B03b, the bottom's inner face, and B04b, the baffle's)
and box/drawings/box_drawings.pdf (all sheets), and B00_tables.md. Every dimension is in millimetres from a named edge of the
panel drawn; each sheet has a table of every hole and cut-out.

Prior art checked: matplotlib's patches and annotate (the analysis charts already use matplotlib); ordinate
dimensioning with a hole table, the usual way cabinet makers' drawings list many holes (one reference corner per
panel). A CAD drawing tool (FreeCAD TechDraw, ezdxf) would need an install; the drawings are simple enough without.
"""
import math
import os
import textwrap
import sys

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                       # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages                  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402

OUT = os.path.join(HERE, 'drawings')
INK, INK2, CUT, HOLE, HIDDEN, BRACE = '#1a1a1a', '#555555', '#c0392b', '#1f5fa8', '#8a8a8a', '#d9c7a3'
PANEL_FILL = '#f3ead8'
HATCH_INK = '#8e44ad'                   # the hatch, and the shorter screws beside it (owner, 2026-12-27)


# ------------------------------------------------------------------ helpers
def fmt(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')


def dim(ax, p0, p1, off, text=None, side=1, fs=7.5, color=INK2):
    """a dimension between p0 and p1 (data coords), drawn `off` away (perpendicular), with extension lines"""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / n * side, dx / n * side
    a0 = (x0 + nx * off, y0 + ny * off)
    a1 = (x1 + nx * off, y1 + ny * off)
    for (px, py), (qx, qy) in ((p0, a0), (p1, a1)):
        ax.plot([px + nx * 2, qx + nx * 3], [py + ny * 2, qy + ny * 3], color=color, lw=0.5)
    ax.annotate('', xy=a1, xytext=a0, arrowprops=dict(arrowstyle='<|-|>', color=color, lw=0.6, shrinkA=0, shrinkB=0,
                                                      mutation_scale=6))
    t = text if text is not None else fmt(n)
    ang = math.degrees(math.atan2(dy, dx))
    if ang > 90 or ang < -90:
        ang += 180
    mx, my = (a0[0] + a1[0]) / 2 + nx * 3.5, (a0[1] + a1[1]) / 2 + ny * 3.5
    ax.text(mx, my, t, rotation=ang, ha='center', va='center', fontsize=fs, color=INK,
            bbox=dict(facecolor='white', edgecolor='none', pad=0.6))


def setup(ax, x0, x1, y0, y1, title=None):
    ax.set_aspect('equal')
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.axis('off')
    if title:
        ax.set_title(title, fontsize=10, color=INK, loc='left')


def panel_rect(ax, w, h, fill=PANEL_FILL):
    ax.add_patch(Rectangle((0, 0), w, h, facecolor=fill, edgecolor=INK, lw=1.2))


def rounded(ax, u0, v0, w, h, r, **style):
    """a w x h rectangle at (u0, v0) with R r corners (the braces' windows, the feet's square tops)"""
    ax.add_patch(FancyBboxPatch((u0 + r, v0 + r), w - 2 * r, h - 2 * r, boxstyle='round,pad=%g' % r, **style))


def hole_table(ax, rows, cols, title):
    ax.axis('off')
    ax.set_title(title, fontsize=9, color=INK, loc='left')
    widths = {6: [0.04, 0.55, 0.06, 0.09, 0.12, 0.12], 3: [0.14, 0.36, 0.50]}.get(len(cols))
    if widths:                          # matplotlib's table does not wrap: wrap each cell to its column (about 105 characters a row)
        rows = [['\n'.join(textwrap.wrap(str(t), max(6, int(w * 105)))) for t, w in zip(row, widths)] for row in rows]
    tb = ax.table(cellText=rows, colLabels=cols, loc='upper left', cellLoc='left', colLoc='left', colWidths=widths)
    tb.auto_set_font_size(False)
    tb.set_fontsize(6.5)
    tb.scale(1, 1.25)
    cells = tb.get_celld()
    for (r, c), cell in cells.items():
        cell.set_edgecolor('#bbbbbb')
        if r == 0:
            cell.set_facecolor('#eeeeee')
    for r, row in enumerate(rows, start=1):        # a wrapped row grows to its lines
        n = max(str(t).count('\n') + 1 for t in row)
        for c in range(len(cols)):
            cells[(r, c)].set_height(cells[(r, c)].get_height() * n)


def title_block(fig, title, sub):
    fig.text(0.012, 0.975, title, fontsize=14, color=INK, weight='bold', va='top')
    fig.text(0.012, 0.94, sub, fontsize=8.5, color=INK2, va='top', wrap=True)
    fig.text(0.988, 0.012, 'full-loudspeaker / box (box_drawings.py) - all sizes in mm - MDF %g mm, baffle %g mm - '
             'outer %g x %g x %g (W x D x H)' % (B.T, B.TB, B.W, B.D, B.H), fontsize=7, color=INK2, ha='right')


def mark(ax, u, v, d, kind, label=None, depth=0):
    """a hole at (u, v): through = filled ring, blind = open circle with a dot, pilot = small cross"""
    if kind == 'cutout':
        ax.add_patch(Circle((u, v), d / 2, facecolor='white', edgecolor=CUT, lw=1.3))
        ax.plot([u - 6, u + 6], [v, v], color=CUT, lw=0.5)
        ax.plot([u, u], [v - 6, v + 6], color=CUT, lw=0.5)
    else:
        ax.add_patch(Circle((u, v), max(d / 2, 1.6), facecolor='white' if depth else HOLE, edgecolor=HOLE, lw=0.9))
        if depth:
            ax.plot([u], [v], marker='.', color=HOLE, ms=2)
    if label:
        ax.text(u + max(d / 2, 2) + 1.5, v + max(d / 2, 2) + 0.5, label, fontsize=6.5, color=HOLE, weight='bold')


# ------------------------------------------------------------------ panel views: (u, v) from the named edges
def view_uv(panel, x, y, z, face='outer'):
    if panel in ('top', 'bottom'):
        return B.from_left(x), B.from_front(y)
    if panel == 'baffle':
        return B.from_left(x), z - (B.ZB + B.T)
    if panel == 'back':
        return (B.W / 2 - x, z - (B.ZB + B.T)) if face == 'outer' else (B.from_left(x), z - (B.ZB + B.T))
    if panel.startswith('side'):
        return y - (B.Y0 + B.TB), z - (B.ZB + B.T)
    raise ValueError(panel)


def corner_cuts(ax, panel, face='outer'):
    """the upper front corner cuts on a panel: what they take off this face hatched (they are sawn on the glued box, so the panel
    itself is cut square), their line on the other face dashed, both in the panel's own view from this face"""
    view = lambda x, y, z: view_uv(panel, x, y, z, face)
    other = 'inner' if face == 'outer' else 'outer'
    for s in (-1, 1):
        for f, style in ((face, dict(facecolor='white', edgecolor=CUT, hatch='////', lw=1.0)),
                         (other, dict(facecolor='none', edgecolor=CUT, ls='--', lw=0.7))):
            poly = B.cut_off(B.face_rect(panel, f), s)
            if poly:
                ax.add_patch(Polygon([view(*q) for q in poly], closed=True, **style))


def backing_blocks(ax, panel, face='outer'):
    """the backing blocks behind this panel, dashed: each block's box seen in the panel's view (a side sees only its own)"""
    for b in B.CUT_BLOCKS:
        if panel.startswith('side') and (b['side'] > 0) != (panel == 'side_right'):
            continue
        uv = [view_uv(panel, x, y, z, face) for x in b['x'] for y in b['y'] for z in b['z']]
        us, vs = [p[0] for p in uv], [p[1] for p in uv]
        ax.add_patch(Rectangle((min(us), min(vs)), max(us) - min(us), max(vs) - min(vs), facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8))


def holes_for(panel, face=None):
    out = []
    for h in B.holes():
        if h.panel != panel and not (panel == 'side' and h.panel.startswith('side')):
            continue
        if face and h.face != face:
            continue
        out.append(h)
    return out


def table_rows(items):
    rows = []
    for idx, (h, u, v) in enumerate(items):
        rows.append([str(idx + 1), h.what, fmt(h.d), 'through' if not h.depth else fmt(h.depth), fmt(u), fmt(v)])
    return rows


def brace_mid_v(into):
    """a brace's mid-thickness, as v (from the side's or back's bottom edge, which stands on the bottom cap)"""
    (_, u1, u0), (_, l1, l0) = B.braces()
    z = (u1 + u0) / 2 if into == 'brace_upper' else (l1 + l0) / 2
    return z - (B.ZB + B.T)


def screws_on(panel, kind=None):
    """the countersunk screws through this panel's face into the next panel's edge, as (u, v) in its outer view; kind: only the
    'long' ones or only the 'short' ones beside the hatch (box_layout.screw_short)"""
    pts = []
    for through, into, along, pos in B.screw_rows():
        if through != panel:
            continue
        for p in pos:
            if kind and (kind == 'short') != B.screw_short(through, into, p):
                continue
            if into.startswith('brace'):
                pts.append((B.W - B.T - p if panel == 'back' else p, brace_mid_v(into)))           # the back seen from behind
                continue
            e = B.screw_from_face(through, into, p)
            if panel in ('top', 'bottom'):
                pts.append(dict(baffle=(p, e), back=(p, B.D - e), side_left=(e, B.TB + p), side_right=(B.W - e, B.TB + p))[into])
            else:
                left = (into == 'side_left') == (panel == 'baffle')                                # the back seen from behind
                pts.append((e if left else B.W - e, p))
    return pts


def screw_text(kind):
    """what the joint screws of this kind are (the drawings' note and B00)"""
    size = B.SCREW['size'] if kind == 'long' else B.SCREW_SHORT['size']
    text = '%s; pilot Ø%s in the edge, Ø%s through this panel, countersunk' % (size, fmt(B.SCREW['pilot']), fmt(B.SCREW['clearance']))
    return text if kind == 'long' else text + '; beside the hatch: %s from the right side\'s outer face, the pilot only %s deep' % (
        fmt(B.SCREW_SHORT['from_face']), fmt(B.SCREW_SHORT['pilot_depth']))


# ------------------------------------------------------------------ sheets
def sheet_panel(pdf, name, panel, w, h, sub, extra=None, face='outer', with_screws=True, legend_v='from the bottom edge',
                legend_u='from the left edge', file=None, auto_dims=True, crop=None, notes=None, left_off=22):
    """one panel's sheet. auto_dims: each cut-out and big hole dimensioned from the reference edges (a sheet with its own dimensions
    in `extra` turns it off); crop: draw only the panel's first `crop` mm of height (a tall panel whose work is at its foot), with no
    overall height; notes: text under the table; left_off: how far the overall height's line stands off the panel"""
    fig = plt.figure(figsize=(16.5, 11.7))
    title_block(fig, name, sub)
    ax = fig.add_axes([0.03, 0.06, 0.52, 0.84])
    pad = 45
    setup(ax, -pad - 30, w + pad, -pad - 10, (crop or h) + pad)
    panel_rect(ax, w, h)
    items = []
    for hh in holes_for(panel, face):
        u, v = view_uv(hh.panel, hh.x, hh.y, hh.z, hh.face)
        items.append((hh, u, v))
    items.sort(key=lambda t: (-t[0].d, t[2], t[1]))
    same = {}                                    # holes on one centre (an E-nut's hole and its bore) share one label
    for idx, (hh, u, v) in enumerate(items):
        same.setdefault((round(u, 1), round(v, 1)), []).append(str(idx + 1))
    for idx, (hh, u, v) in enumerate(items):
        kind = 'cutout' if 'cut-out' in hh.what else 'hole'
        ids = same[(round(u, 1), round(v, 1))]
        mark(ax, u, v, hh.d, kind, ', '.join(ids) if ids[0] == str(idx + 1) else None, hh.depth)
    if with_screws:
        for kind, col in (('long', INK2), ('short', HATCH_INK)):
            for u, v in screws_on(panel, kind):
                ax.plot([u], [v], marker='x', color=col, ms=4, mew=0.8 if kind == 'long' else 1.2)
    if extra:
        extra(ax)
    # overall size
    dim(ax, (0, 0), (w, 0), 22, side=-1)
    if crop:
        ax.text(w / 2, crop + 12, '(the panel goes on up to %s: B04)' % fmt(h), ha='center', fontsize=7.5, color=INK2)
    else:
        dim(ax, (0, 0), (0, h), left_off, side=1)
    if auto_dims:
        for idx, (hh, u, v) in enumerate(items):
            if 'cut-out' in hh.what or hh.d >= 10:
                dim(ax, (0, v), (u, v), 0, text=fmt(u), side=1, fs=7)
                dim(ax, (u, 0), (u, v), 0, text=fmt(v), side=-1, fs=7)
    ax.text(-pad - 25, -pad + 5, 'reference corner (0, 0): %s, %s' % (legend_u, legend_v), fontsize=7.5, color=INK2)
    tax = fig.add_axes([0.57, 0.08, 0.42, 0.80])          # below a two-line description (B03)
    rows = table_rows(items)
    hole_table(tax, rows, ['#', 'what', 'Ø', 'depth', 'u', 'v'],
               'Holes and cut-outs (centres): u %s, v %s' % (legend_u, legend_v))
    if notes:
        tax.text(0.0, 0.2 if with_screws and screws_on(panel) else 0.02, '\n'.join(textwrap.fill(n, 125) for n in notes.split('\n')),
                 fontsize=6.5, color=INK2, transform=tax.transAxes, va='bottom')
    if with_screws and screws_on(panel):
        at = lambda sc: ', '.join('(%s, %s)' % (fmt(u), fmt(v)) for u, v in sorted(sc))
        long, short = screws_on(panel, 'long'), screws_on(panel, 'short')
        text = ['x = joint screw (%s), on the middle of the receiving edge or brace: %d on this panel. They clamp the glue; fill and sand '
                'before painting. Positions, %s / %s: %s' % (screw_text('long'), len(long), legend_u, legend_v, at(long))] if long else []
        if short:
            text.append('Purple x = shorter screws, %d on this panel: %s. Positions: %s' % (len(short), screw_text('short'), at(short)))
        tax.text(0.0, 0.02, '\n'.join(textwrap.fill(t, 125) for t in text), fontsize=6.5, color=INK2, transform=tax.transAxes,
                 va='bottom')
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, (file or name.split(' ')[0]) + '.png'), dpi=110)
    plt.close(fig)


def sheet_overview(pdf):
    fig = plt.figure(figsize=(16.5, 11.7))
    title_block(fig, 'B01 Overview', 'One box of the pair. Front, right side (from outside, front on the left), top (a plan with '
                'the floor, the heat sink and the braces drawn through it), and a section through the middle seen from the right. Hidden '
                'parts dashed; the crossover board and its feet dotted.')
    (_, u1, u0), (_, l1, l0) = B.braces()
    zb = B.ZB

    def zz(z):
        return z - zb

    def cut_faces(ax, uv, sides=(-1, 1)):
        """the corner cuts' faces seen in a view: each a triangle (box_layout cut_triangle), hatched"""
        for s in sides:
            ax.add_patch(Polygon([uv(*p) for p in B.cut_triangle(s)], closed=True, facecolor='white', edgecolor=CUT, hatch='////', lw=1.0))

    # front view
    ax = fig.add_axes([0.02, 0.06, 0.22, 0.84])
    setup(ax, -60, B.W + 40, -50, B.H + 40, 'Front')
    ax.add_patch(Rectangle((0, 0), B.W, B.H, facecolor=PANEL_FILL, edgecolor=INK, lw=1.2))
    ax.plot([0, B.W], [B.T, B.T], color=INK2, lw=0.6)
    ax.plot([0, B.W], [B.H - B.T, B.H - B.T], color=INK2, lw=0.6)
    wz = zz(B.WOOFER_Z)
    ax.add_patch(Circle((B.W / 2, wz), B.WOOFER_CUTOUT_D / 2, facecolor='white', edgecolor=CUT, lw=1.2))
    ax.add_patch(Circle((B.W / 2, wz), B.WOOFER_FRAME_D / 2, facecolor='none', edgecolor=HIDDEN, lw=0.8, ls='--'))
    for z, lab in ((u1, 'upper brace'), (l1, 'lower brace')):
        ax.add_patch(Rectangle((B.T, zz(z) - B.BRACE_T), B.IW, B.BRACE_T, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.7))
    (hx0, hy0, hz0), (hx1, hy1, hz1) = B.heat_sink_box()
    ax.add_patch(Rectangle((B.from_left(hx0), zz(hz0)), hx1 - hx0, hz1 - hz0, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.7))
    ax.text(B.W / 2, zz((hz0 + hz1) / 2), "Rw's heat sink\non the baffle's\ninner face", ha='center', va='center', fontsize=6.5, color=INK2)
    dim(ax, (0, 0), (B.W, 0), 22, side=-1)
    dim(ax, (0, 0), (0, B.H), 30, side=1)
    dim(ax, (B.W, wz), (B.W, B.H), 18, text=fmt(B.H - wz), side=1)
    ax.text(B.W / 2, wz - 8, 'woofer\ncut-out Ø%g\nrecess Ø%g x %g' % (B.WOOFER_CUTOUT_D, B.WOOFER_RECESS_D, B.WOOFER_RECESS), ha='center', va='top', fontsize=7, color=CUT)
    cut_faces(ax, lambda x, y, z: (B.from_left(x), zz(z)))
    dim(ax, (B.W - B.CUT_LEG, B.H), (B.W, B.H), 10, side=1)
    ax.text(B.W / 2, B.H + 26, 'corner cuts %g x %g x %g, sawn on the glued box' % ((B.CUT_LEG,) * 3), ha='center', fontsize=6.5, color=CUT)
    # side view (right side, from outside: front on the left)
    ax = fig.add_axes([0.25, 0.06, 0.25, 0.84])
    setup(ax, -60, B.D + 40, -50, B.H + 40, 'Right side (from outside)')
    ax.add_patch(Rectangle((0, 0), B.D, B.H, facecolor=PANEL_FILL, edgecolor=INK, lw=1.2))
    for x in (B.TB, B.D - B.T):
        ax.plot([x, x], [B.T, B.H - B.T], color=INK2, lw=0.6)
    ax.plot([0, B.D], [B.T, B.T], color=INK2, lw=0.6)
    ax.plot([0, B.D], [B.H - B.T, B.H - B.T], color=INK2, lw=0.6)
    ry, rz = B.from_front(B.RADIATOR_Y), zz(B.radiator_z())
    ax.add_patch(Circle((ry, rz), B.RAD_CUTOUT_D / 2, facecolor='white', edgecolor=CUT, lw=1.2))
    ax.add_patch(Circle((ry, rz), B.RAD_RECESS_D / 2, facecolor='none', edgecolor=CUT, lw=0.8))
    for z in (u1, l1):
        ax.add_patch(Rectangle((B.TB, zz(z) - B.BRACE_T), B.ID, B.BRACE_T, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.7))
    bb = B.board_box()
    ax.add_patch(Rectangle((B.from_front(bb['y0']), zz(bb['z_under'])), bb['y1'] - bb['y0'], bb['z_parts'] - bb['z_under'],
                           facecolor='none', edgecolor=HIDDEN, ls=':', lw=0.8))
    ax.text(B.from_front(bb['y0']) + 4, zz(bb['z_parts']) + 4, 'crossover board (parts up to %g above it)' % B.BOARD['parts_h'],
            fontsize=6.5, color=INK2)
    ax.add_patch(Rectangle((B.from_front(hy0), zz(hz0)), hy1 - hy0, hz1 - hz0, facecolor='none', edgecolor=INK2, ls='--', lw=0.7))
    for what, ls in (('recess', '-'), ('opening', '--')):
        h0_, h1_, k0_, k1_ = B.hatch_rect(what)
        rounded(ax, B.TB + h0_, B.T + k0_, h1_ - h0_, k1_ - k0_, B.hatch_corner_r(what), facecolor='none', edgecolor=HATCH_INK, ls=ls, lw=0.9)
    ax.text(B.TB + sum(B.hatch_rect('recess')[:2]) / 2, B.T + B.hatch_rect('recess')[3] - 12, 'hatch lid (this side only)', fontsize=6.5,
            color=HATCH_INK, ha='center', va='center')
    ax.text(5, -42, "dotted: the crossover board's room; dashed: Rw's heat sink (on the baffle) and the braces; the board lies "
            'on the blocks.', fontsize=6.5, color=INK2)
    dim(ax, (0, 0), (B.D, 0), 22, side=-1)
    dim(ax, (0, rz), (ry, rz), 0, side=1, fs=7)
    dim(ax, (B.D, 0), (B.D, rz), 14, side=1, text=fmt(rz))
    dim(ax, (B.D, 0), (B.D, zz(l1)), 30, side=1, text=fmt(zz(l1)))
    dim(ax, (B.D, 0), (B.D, zz(u1)), 46, side=1, text=fmt(zz(u1)))
    ax.text(ry, rz - 8, 'radiator\ncut-out Ø%g\nrecess Ø%g x %g' % (B.RAD_CUTOUT_D, B.RAD_RECESS_D, B.RAD_RECESS), ha='center', va='top', fontsize=7, color=CUT)
    cut_faces(ax, lambda x, y, z: (B.from_front(y), zz(z)), sides=(1,))
    for b in B.CUT_BLOCKS[1:]:                                       # the right one, behind the side
        ax.add_patch(Rectangle((B.from_front(b['y'][0]), zz(b['z'][0])), b['y'][1] - b['y'][0], b['z'][1] - b['z'][0],
                               facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.7))
    pz = B.POST_FROM_BOTTOM
    ax.plot([B.D], [pz], marker='o', color=HOLE, ms=3)
    ax.text(B.D + 3, pz + 6, 'posts', fontsize=6.5, color=HOLE)
    # top view
    ax = fig.add_axes([0.51, 0.52, 0.2, 0.4])
    setup(ax, -50, B.W + 40, -45, B.D + 30, 'Top (front at the bottom)')
    ax.add_patch(Rectangle((0, 0), B.W, B.D, facecolor=PANEL_FILL, edgecolor=INK, lw=1.2))
    for hh in holes_for('top'):
        u, v = view_uv('top', hh.x, hh.y, hh.z)
        mark(ax, u, v, hh.d if hh.d else 8, 'hole', None, hh.depth)
    cut_faces(ax, lambda x, y, z: (B.from_left(x), B.from_front(y)))
    for x0, x1, y0, y1 in B.brace_windows():                         # the braces' cross: the upper and the lower one alike
        rounded(ax, B.from_left(x0), B.from_front(y0), x1 - x0, y1 - y0, B.BRACE_CORNER_R, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.7)
    wx, wy = B.wire_hole_xy()
    ax.add_patch(Circle((B.from_left(wx), B.from_front(wy)), B.WIRE_HOLE_D / 2, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.7))
    bb = B.board_box()
    ax.add_patch(Rectangle((B.from_left(bb['x0']), B.from_front(bb['y0'])), bb['x1'] - bb['x0'], bb['y1'] - bb['y0'], facecolor='none',
                           edgecolor=INK2, ls=':', lw=0.9))
    for x, y, on in B.board_feet():
        ax.add_patch(Circle((B.from_left(x), B.from_front(y)), B.FOOT['tube_od'] / 2, facecolor='#7fb3d5', edgecolor=INK, lw=0.5))
    ax.add_patch(Rectangle((B.from_left(hx0), B.from_front(hy0)), hx1 - hx0, hy1 - hy0, facecolor=INK2, edgecolor=INK, lw=0.5))
    dim(ax, (0, 0), (B.W, 0), 18, side=-1)
    dim(ax, (0, 0), (0, B.D), 18, side=1)
    fig.text(0.51, 0.49, textwrap.fill('Plan, seen through the top. Dashed: the braces\' four windows (R%g) and the wire hole '
                                       '(Ø%g), the same on the upper and the lower brace. Dotted: the crossover board, %g x %g, on '
                                       'the four corner blocks; its six feet (blue): four over the blocks, two on the floor. Dark '
                                       'bar at the front: Rw\'s heat sink. B03b draws the floor.' % (
                                           B.BRACE_CORNER_R, B.WIRE_HOLE_D, *B.XBOARD['size']), 62), fontsize=7, color=INK2, va='top')
    # section A-A through the middle, seen from the right (front on the left)
    ax = fig.add_axes([0.71, 0.06, 0.28, 0.86])
    setup(ax, -40, B.D + 50, -50, B.H + 60, 'Section through the middle (seen from the right)')
    for p in B.panels():
        if p.name.startswith('side'):
            continue
        ax.add_patch(Rectangle((B.from_front(p.y0), zz(p.z0)), p.dy, p.dz, facecolor='#e0cfa8', edgecolor=INK, lw=0.9))
    wy = B.from_front(B.wire_hole_xy()[1])
    for z in (u1, l1):                          # the middle cuts each brace along its front-to-back bar: the whole depth, less the wire hole
        for a, b in ((B.TB, wy - B.WIRE_HOLE_D / 2), (wy + B.WIRE_HOLE_D / 2, B.D - B.T)):
            ax.add_patch(Rectangle((a, zz(z) - B.BRACE_T), b - a, B.BRACE_T, facecolor=BRACE, edgecolor=INK, lw=0.7))
    # woofer: flange, basket outline, motor
    wf = 0.0
    ax.add_patch(Rectangle((0, wz - B.WOOFER_RECESS_D / 2), B.WOOFER_RECESS, B.WOOFER_RECESS_D, facecolor='white', edgecolor=INK, lw=0.6))
    ax.add_patch(Rectangle((B.WOOFER_INSET - B.WOOFER_FLANGE_T, wz - B.WOOFER_FRAME_D / 2), B.WOOFER_FLANGE_T, B.WOOFER_FRAME_D, facecolor='#bbbbbb', edgecolor=INK, lw=0.6))
    yb = B.WOOFER_INSET + B.WOOFER_BEHIND_FLANGE
    lm, rm, rb = sum(l for _, l in B.WOOFER_MOTOR), max(r for r, _ in B.WOOFER_MOTOR), B.WOOFER_MOTOR[-1][0]
    ax.add_patch(Rectangle((yb - lm, wz - rm), lm, 2 * rm, facecolor='#999999', edgecolor=INK, lw=0.6))
    ax.plot([B.WOOFER_INSET, yb - lm, yb - lm, B.WOOFER_INSET], [wz + B.WOOFER_BASKET_R, wz + rb, wz - rb, wz - B.WOOFER_BASKET_R], color=INK2, lw=0.6)
    # the crossover board (cut along its middle), the blocks and feet beyond the cut (dashed), Rw on its plate, cable guide, posts
    bb = B.board_box()
    y0, y1 = B.from_front(bb['y0']), B.from_front(bb['y1'])
    ax.add_patch(Rectangle((y0, zz(bb['z_under'])), y1 - y0, B.BOARD['t'], facecolor='#7fb3d5', edgecolor=INK, lw=0.6))
    ax.add_patch(Rectangle((y0, zz(bb['z_face'])), y1 - y0, B.BOARD['parts_h'], facecolor='none', edgecolor=HIDDEN, ls=':', lw=0.7))
    for by in (B.TB, B.D - B.T - B.CORNER_BLOCK['size']):
        ax.add_patch(Rectangle((by, B.T), B.CORNER_BLOCK['size'], B.BLOCKS_H, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.7))
    for x, y, on in B.board_feet():
        ax.add_patch(Rectangle((B.from_front(y) - B.FOOT['tube_od'] / 2, B.T + (B.BLOCKS_H if on == 'block' else 0.0)), B.FOOT['tube_od'],
                               zz(bb['z_under']) - B.T - (B.BLOCKS_H if on == 'block' else 0.0), facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.6))
    (px0, py0, pz0), (px1, py1, pz1) = B.heat_sink_box()
    (_, qy0, qz0), (_, qy1, qz1) = B.rw_box()
    ax.add_patch(Rectangle((B.from_front(py0), zz(pz0)), py1 - py0, pz1 - pz0, facecolor='#bfc9ce', edgecolor=INK, lw=0.6))
    ax.add_patch(Rectangle((B.from_front(qy0), zz(qz0)), qy1 - qy0, qz1 - qz0, facecolor='#999999', edgecolor=INK, lw=0.6))
    ax.text(B.from_front(qy1) + 6, zz(pz1) - 10, "Rw on its heat sink, on the baffle's inner face\n(%g to %g above the floor)" % (
        B.HEATSINK['z0_above_floor'], B.HEATSINK['z0_above_floor'] + B.HEATSINK['h']), fontsize=6.5, color=INK2, va='top')
    ax.text((y0 + y1) / 2, zz(bb['z_parts']) - 8, 'crossover board, face up', ha='center', va='top', fontsize=6.5, color=INK2)
    gy = B.from_front(B.L.CABLE_HOLE[1])
    ax.add_patch(Rectangle((gy - B.L.CABLE_GUIDE['lip_d'] / 2, B.H - B.T - B.L.CABLE_GUIDE['lip_t']), B.L.CABLE_GUIDE['lip_d'], B.L.CABLE_GUIDE['lip_t'], facecolor='#7fb3d5', edgecolor=INK, lw=0.5))
    ax.add_patch(Rectangle((gy - B.L.CABLE_GUIDE['body_d'] / 2, B.H - B.T - B.L.CABLE_GUIDE['proud']), B.L.CABLE_GUIDE['body_d'], B.L.CABLE_GUIDE['proud'], facecolor='#7fb3d5', edgecolor=INK, lw=0.5))
    ax.add_patch(Rectangle((gy - B.L.CABLE_GUIDE['body_d'] / 2, B.H), B.L.CABLE_GUIDE['body_d'], B.L.CABLE_GUIDE['proud'], facecolor='#7fb3d5', edgecolor=INK, lw=0.5))
    ax.plot([B.D - B.T - B.POST_INSIDE, B.D + 30], [pz, pz], color=HOLE, lw=2)
    ax.text(B.D + 4, pz + 8, 'binding\nposts', fontsize=6.5, color=HOLE)
    for z, lab in ((zz(u1) - B.BRACE_T / 2, 'upper brace'), (zz(l1) - B.BRACE_T / 2, 'lower brace')):
        ax.text(B.D / 2, z, lab, ha='center', va='center', fontsize=7, color=INK2)
    dim(ax, (B.D, B.H), (B.D, zz(u1)), 30, side=-1, text=fmt(B.H - zz(u1)))
    dim(ax, (B.D, B.H), (B.D, zz(l1)), 46, side=-1, text=fmt(B.H - zz(l1)))
    dim(ax, (0, B.H), (0, wz), 22, side=1, text=fmt(B.H - wz))
    ax.text(5, -35, textwrap.fill('Heights on the right: below the top face. Woofer centre %s below the top; radiators %s; braces (top '
                                  'faces) %s and %s. Above the inner floor: the board\'s underside %s, its parts up to %s; Rw\'s heat '
                                  'sink %g to %g.' % (fmt(B.H - wz), fmt(B.H - rz), fmt(B.H - zz(u1)), fmt(B.H - zz(l1)),
                                              fmt(bb['z_under'] - B.ZB - B.T), fmt(bb['z_parts'] - B.ZB - B.T), B.HEATSINK['z0_above_floor'],
                                              B.HEATSINK['z0_above_floor'] + B.HEATSINK['h']), 70), fontsize=7, color=INK2, va='top')
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, 'B01_overview.png'), dpi=110)
    plt.close(fig)


def sheet_brace(pdf):
    fig = plt.figure(figsize=(16.5, 11.7))
    title_block(fig, 'B07 Brace (make 2 per box)', 'One piece of %s mm MDF with a cross of two bars and four windows, glued to all four walls. '
                'Seen from above, the front edge (against the baffle) at the bottom.' % fmt(B.BRACE_T))
    ax = fig.add_axes([0.04, 0.08, 0.55, 0.82])
    w, d = B.IW, B.ID
    ww, wd = B.brace_window()
    rail, bar = B.BRACE_RAIL, B.BRACE_BAR
    setup(ax, -60, w + 60, -55, d + 40)
    panel_rect(ax, w, d)
    v_front = B.Y0 + B.TB
    for x0, x1, y0, y1 in B.brace_windows():
        rounded(ax, x0 + w / 2, y0 - v_front, x1 - x0, y1 - y0, B.BRACE_CORNER_R, facecolor='white', edgecolor=CUT, lw=1.2)
    hx, hy = B.wire_hole_xy()
    ax.add_patch(Circle((hx + w / 2, hy - v_front), B.WIRE_HOLE_D / 2, facecolor='white', edgecolor=HOLE, lw=1.2))
    ax.text(hx + w / 2 + B.WIRE_HOLE_D / 2 + 3, hy - v_front + 8, '1', fontsize=8, color=HOLE, weight='bold')
    # the bars' and rails' sizes, then the windows, as chains along the front edge and the left edge
    cu = [0, rail, rail + ww, rail + ww + bar, rail + 2 * ww + bar, w]
    cv = [0, rail, rail + wd, rail + wd + bar, rail + 2 * wd + bar, d]
    for a, b in zip(cu, cu[1:]):
        dim(ax, (a, 0), (b, 0), 10, side=-1)
    for a, b in zip(cv, cv[1:]):
        dim(ax, (0, a), (0, b), 10, side=1)
    dim(ax, (0, 0), (w, 0), 24, side=-1)
    dim(ax, (0, 0), (0, d), 24, side=1)
    dim(ax, (w / 2, d), (w / 2, d - rail / 2), 16, side=-1, text=fmt(rail / 2), fs=6.5)
    ax.text(w / 2, -52, 'front edge (against the baffle)', ha='center', fontsize=8, color=INK2)
    ax.text(w / 2, d + 25, 'back edge (against the back panel)', ha='center', fontsize=8, color=INK2)
    (_, u1, _), (_, l1, _) = B.braces()
    tax = fig.add_axes([0.62, 0.1, 0.36, 0.78])
    rows = [['outer size', '%s x %s x %s' % (fmt(w), fmt(d), fmt(B.BRACE_T)), 'exactly the inside: rip on the same fence setting as the sides\' depth'],
            ['rails', '%s wide all round' % fmt(rail), 'the frame that is glued to all four walls: keep it whole, the windows are cut inside it'],
            ['bars', '%s wide, on the centre lines' % fmt(bar), 'one front to back, in the middle (%s from each side edge); one side to side, centred %s from the '
             'front edge, level with the radiators\' centres' % (fmt(w / 2 - bar / 2), fmt(d / 2))],
            ['windows (4)', '%s x %s, corners R%s' % (fmt(ww), fmt(wd), fmt(B.BRACE_CORNER_R)),
             '%s %% of the section open (the two braces take %s L of air); the wires and the air pass through them'
             % (fmt(100 * 4 * ww * wd / (w * d)), '%.3f' % (2 * B.brace_volume_l()))],
            ['cutting the windows', 'through BX_BraceTemplate', 'box/print/BX_BraceTemplate.stl, built by build_guards.py: trace the four windows through it, jigsaw 2 to 3 mm inside the lines, then rout once '
             'round each with a top-bearing pattern bit (12.7 or 12 mm, cutting length at least 25), the bearing on the guide (spec 8.3; docs/box-build.md, section 5.6)'],
            ['hole 1', 'Ø%s through, %s from the back edge, on the middle' % (fmt(B.WIRE_HOLE_D), fmt(rail / 2)),
             'where the middle bar meets the back rail; the woofer\'s pair and the coax\'s two flat cords come down the back wall through it. Drill at the guide\'s Ø3 mark (the word BACK is cut beside it)'],
            ['upper brace', 'top face %s below the box top (%s from the bottom face)' % (fmt(B.ZT - u1), fmt(u1 - B.ZB)),
             'a height of its own, not the woofer\'s: its cut-out ends %s above it' % fmt(B.WOOFER_Z - B.WOOFER_CUTOUT_D / 2 - u1)],
            ['lower brace', 'top face %s below the box top (%s from the bottom face)' % (fmt(B.ZT - l1), fmt(l1 - B.ZB)), 'just under the radiators\' keep-out'],
            ['fixing', 'glue on all four edges; 2 screws through each side and 2 through the back, %s from the brace\'s ends, at its mid-thickness' % fmt(B.SCREW['edge']),
             'none through the baffle (the show face): glue and clamp it. Screw positions: B05, B06, B06r']]
    hole_table(tax, rows, ['', 'size', 'notes'], 'Brace')
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, 'B07_brace.png'), dpi=110)
    plt.close(fig)


def sheet_cutting(pdf):
    """one 2440 x 1220 sheet for the pair's wall-thickness parts; the two 22 mm baffles from a second sheet or cut to size"""
    fig = plt.figure(figsize=(16.5, 11.7))
    title_block(fig, 'B08 Cutting plan (the pair)', 'All %s mm parts of both boxes from one 2440 x 1220 x %s MDF sheet; kerf %s. '
                'Rip the strips first (or have the merchant rip them), then cross-cut on one stop per size.' % (fmt(B.T), fmt(B.T), fmt(KERF)))
    ax = fig.add_axes([0.03, 0.12, 0.94, 0.75])
    SW, SH = 2440.0, 1220.0
    setup(ax, -40, SW + 40, -175, SH + 40)
    ax.add_patch(Rectangle((0, 0), SW, SH, facecolor='#faf6ee', edgecolor=INK, lw=1.0))
    parts = cutting_layout()
    for name, x, y, w, h in parts:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=PANEL_FILL, edgecolor=INK, lw=0.9))
        ax.text(x + w / 2, y + h / 2, '%s\n%s x %s' % (name, fmt(w), fmt(h)), ha='center', va='center', fontsize=7.5, color=INK)
    ax.text(SW - 40, B.IH + KERF + B.D - 40, 'the lids: cut them last,\nto fit their recesses (B06l)', ha='right', fontsize=7, color=HATCH_INK)
    nb, cb = 2 * len(B.CUT_BLOCKS) * B.CUT_BLOCK['layers'], B.CUT_BLOCK['size']
    ax.text(0, -85, 'Strip 1 (%s wide, ripped along the 2440 length): 4 sides and 2 backs. Strip 2 (%s wide): 4 caps, 4 braces and the 2 hatch lids.\n'
            'Off-cut %s wide: rip one %s strip from it and cross-cut 16 corner blocks %s x %s (about 1010 mm of it), rip one %s strip '
            'and cross-cut %d backing blocks %s x %s (about %s mm of it),\nand keep the rest for test pieces (the router jig, the '
            'T-nuts, the E-nuts, the threaded inserts, the guard sockets).' % (
                fmt(B.IH), fmt(B.D), fmt(SH - B.IH - B.D - 2 * KERF), fmt(B.CORNER_BLOCK['size']), fmt(B.CORNER_BLOCK['size']),
                fmt(B.CORNER_BLOCK['size']), fmt(cb), nb, fmt(cb), fmt(cb), fmt(5 * math.ceil(nb * (cb + KERF) / 5))),
            fontsize=8, color=INK2)
    ax.text(0, -160, 'Baffles: 2 x %s x %s from 22 mm MDF (one 1220 x 610 x 22 piece, or cut to size).' % (fmt(B.W), fmt(B.IH)),
            fontsize=8, color=INK2)
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, 'B08_cutting_plan.png'), dpi=110)
    plt.close(fig)


def sheet_lid(pdf):
    """the hatch's lid: its outside face with the step dashed, and a section through its edge, closed on the ledge"""
    l0, l1, h0, h1 = B.hatch_rect('lip')
    m0, m1, k0, k1 = [a - b for a, b in zip(B.hatch_rect('middle'), (l0, l0, h0, h0))]
    w, h, lip, ledge, sq = l1 - l0, h1 - h0, B.hatch_lip_t(), B.hatch_ledge_t(), B.HATCH['foam_squeezed']
    fig = plt.figure(figsize=(16.5, 11.7))
    title_block(fig, 'B06l Hatch lid (make 1 per box)', 'Left: the lid from outside, its front edge on the left. One piece of %s mm MDF: the '
                'edge is cut back from inside to a lip %s thick, %s wide. Right: a section through its edge, closed. Cut it after the '
                'recess and the opening, and fit it to them: %s mm of room all round.' % (fmt(B.T), fmt(lip), fmt(m0), fmt(B.HATCH['lip_gap'])))
    ax = fig.add_axes([0.03, 0.30, 0.55, 0.58])
    setup(ax, -45, w + 30, -45, h + 25)
    rounded(ax, 0, 0, w, h, B.hatch_corner_r('lip'), facecolor=PANEL_FILL, edgecolor=INK, lw=1.2)
    rounded(ax, m0, k0, m1 - m0, k1 - k0, B.hatch_corner_r('middle'), facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8)
    sc = sorted((u - l0, v - h0) for u, v in B.hatch_screws())
    for u, v in sc:
        ax.add_patch(Circle((u, v), B.HATCH_SCREW['head_d'] / 2, facecolor='white', edgecolor=HATCH_INK, lw=0.9))
        ax.add_patch(Circle((u, v), B.HATCH_SCREW['clearance'] / 2, facecolor='none', edgecolor=HATCH_INK, lw=0.7))
    us, vs = sorted({round(u, 4) for u, _ in sc}), sorted({round(v, 4) for _, v in sc})
    for a, b in zip([0] + us, us + [w]):
        dim(ax, (a, 0), (b, 0), 12, side=-1, fs=7)
    for a, b in zip([0] + vs, vs + [h]):
        dim(ax, (0, a), (0, b), 12, side=1, fs=7)
    dim(ax, (0, 0), (w, 0), 28, side=-1)
    dim(ax, (0, 0), (0, h), 28, side=1)
    ax.text(w / 2, h / 2, 'dashed: the middle, %s x %s, full thickness\ncorners: lip R%s, middle R%s' % (
        fmt(m1 - m0), fmt(k1 - k0), fmt(B.hatch_corner_r('lip')), fmt(B.hatch_corner_r('middle'))), ha='center', va='center', fontsize=8, color=INK2)
    # the section: x along the side's height (the opening to the right), y in from the outer face, downwards
    ax = fig.add_axes([0.60, 0.42, 0.38, 0.42])
    setup(ax, -14, 62, -B.T - 9, 9, 'Section through the lid\'s edge, closed (outside at the top)')
    r, led, dep = 12.0, B.HATCH['ledge'], B.HATCH['recess_depth']                    # the recess's edge drawn at x = r
    ax.add_patch(Polygon([(-8, 0), (r, 0), (r, -dep), (r + led, -dep), (r + led, -B.T), (-8, -B.T)], closed=True, facecolor=PANEL_FILL, edgecolor=INK, lw=1.1))
    e, f = r + B.HATCH['lip_gap'], r + led + B.HATCH['middle_gap']
    ax.add_patch(Polygon([(e, 0), (56, 0), (56, -B.T), (f, -B.T), (f, -lip), (e, -lip)], closed=True, facecolor=BRACE, edgecolor=INK, lw=1.1))
    fx = r + led / 2
    ax.add_patch(Rectangle((fx - B.HATCH['foam'][1] / 2, -dep), B.HATCH['foam'][1], sq, facecolor='#555555', edgecolor='none'))
    ax.add_patch(Rectangle((fx - 3.05, -dep - B.INSERT['M4']['l']), 6.1, B.INSERT['M4']['l'], facecolor='#bbbbbb', edgecolor=INK2, lw=0.7))
    hd, hh = B.HATCH_SCREW['head_d'] / 2, B.HATCH_SCREW['head_h']
    ax.add_patch(Polygon([(fx - hd, 0), (fx + hd, 0), (fx + 2, -hh), (fx + 2, -B.HATCH_SCREW['l']), (fx - 2, -B.HATCH_SCREW['l']), (fx - 2, -hh)],
                         closed=True, facecolor='#dfe6ee', edgecolor=HATCH_INK, lw=0.9))
    for x, y, tx, ty, t in ((-4, -4, -12, 5, 'right side'), (44, -9, 40, 5, 'lid'), (fx - 4, -dep + sq / 2, -12, -B.T - 6.5, 'foam 3 x 10, squeezed to %s' % fmt(sq)),
                            (fx + 2.5, -15, 26, -B.T - 6.5, 'M4 x 10 insert, its inner end closed with epoxy')):
        ax.annotate(t, (x, y), (tx, ty), fontsize=7.5, color=INK2, arrowprops=dict(arrowstyle='-', color=INK2, lw=0.6))
    dim(ax, (56, 0), (56, -lip), 4, side=1, text=fmt(lip), fs=7)
    dim(ax, (-8, 0), (-8, -dep), 3, side=-1, text=fmt(dep), fs=7)
    dim(ax, (r, -B.T), (r + led, -B.T), 2, side=-1, text=fmt(led), fs=7)
    fig.text(0.03, 0.07, '\n'.join(textwrap.fill(t, 190) for t in (
        'Screws: %d x %s, Ø%s through the lip, countersunk Ø9. Positions from the lid\'s front and bottom edges: %s.' % (
            len(sc), B.HATCH_SCREW['size'], fmt(B.HATCH_SCREW['clearance']), ', '.join('(%s, %s)' % (fmt(u), fmt(v)) for u, v in sc)),
        'Only %s mm of MDF stays under each screw head: soak every countersink with thin superglue, let it set, and turn the screws by hand.' % fmt(lip - hh),
        'The inserts go into the ledge flush. If they or the foam stand proud, the lid does.')), fontsize=8.5, color=INK2, va='bottom')
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, 'B06l_hatch_lid.png'), dpi=110)
    plt.close(fig)


KERF = 3.2
# the floor's felt, cut round each floor foot's tube. Ø30, 9 mm to spare each side of the Ø12 tube (final review of 2026-12-26,
# superseding ruling R4's Ø16): a hand-cut hole in 10 mm felt, centred on the foot's insert (set before the glue-up since the
# owner's inserts of 2026-12-26; until then the pilot was marked later, through the board's own feet), must clear the tube, which
# on the felt would lift its foot 10 mm. Near the side walls the hole meets the wall: a notch to the wall does as well (guide, 7.11)
FELT_HOLE_D = 30.0
FELT_OFF_GLUE = 5.0     # the felt stops this far off every glue land (final review, ledger 144)


def cutting_layout() -> list:
    out = []
    x = 0.0
    for name, w in (('side', B.ID), ('side', B.ID), ('side', B.ID), ('side', B.ID), ('back', B.W), ('back', B.W)):
        out.append((name, x, 0.0, w, B.IH))
        x += w + KERF
    y2 = B.IH + KERF
    x = 0.0
    for _ in range(4):
        out.append(('top/bottom', x, y2, B.W, B.D))
        x += B.W + KERF
    for _ in range(4):
        out.append(('brace', x, y2, B.IW, B.ID))
        x += B.IW + KERF
    l0, l1, h0, h1 = B.hatch_rect('lip')
    for _ in range(2):
        out.append(('hatch lid', x, y2, h1 - h0, l1 - l0))
        x += h1 - h0 + KERF
    return out


PANEL_VIEWS = (('top', 'outer', 'B02', 'from the left edge (seen from the front)', 'from the front edge'),
               ('bottom', 'outer', 'B03', 'from the left edge (seen from the front)', 'from the front edge'),
               ('bottom', 'inner', 'B03b', 'from the left edge (seen from above, front at the bottom)', 'from the front edge'),
               ('baffle', 'outer', 'B04', 'from the left edge (seen from the front)', 'from the bottom edge'),
               ('baffle', 'inner', 'B04b', 'from the left edge (as B04: the holes are symmetric)', 'from the bottom edge, the inner floor'),
               ('back', 'outer', 'B05', 'from the left edge (seen from behind)', 'from the bottom edge'),
               ('side_left', 'outer', 'B06', 'from the front edge', 'from the bottom edge'),
               ('side_right', 'outer', 'B06r', 'from the front edge', 'from the bottom edge'))
SHEET_NOTES = {'B03b': 'The crossover board\'s six feet stand on M3 x 8 threaded inserts (%s), set flush on the bench before the '
                       'glue-up (docs/box-build.md, 5.5): the four over the corner blocks in the blocks\' tops, the two at mid-length in '
                       'the floor; %s with an %s, through each foot\'s grommet into its insert. Ø%s x %s: Ø%s is a start, from '
                       'Accu-Components\' chart for comparable inserts (%s-%s), not the seller\'s figure: try one in an off-cut first.' % (
                           B.INSERT_MAKE, B.BOARD_SCREW['size'], B.BOARD_SCREW['washer'], fmt(B.INSERT['M3']['hole_d']),
                           fmt(B.insert_depth('M3')), fmt(B.INSERT['M3']['hole_d']), '%.1f' % B.INSERT['M3']['chart'][0],
                           '%.1f' % B.INSERT['M3']['chart'][1]),
               'B04b': 'Rw\'s heat sink stands with its fins\' tips on the baffle, on M4 x 10 threaded inserts (%s): set them flush on the '
                       'bench before the glue-up (through the hatch a drill does not reach them), marked through the heat sink itself; '
                       '%s through its base, between two fins, into each. Ø%s x %s: Ø%s is a start, from Accu-Components\' chart for '
                       'comparable inserts (%s-%s), not the seller\'s figure: try one in an off-cut first.' % (
                           B.INSERT_MAKE, B.PLATE_SCREW['size'], fmt(B.INSERT['M4']['hole_d']), fmt(B.insert_depth('M4')),
                           fmt(B.INSERT['M4']['hole_d']), '%.1f' % B.INSERT['M4']['chart'][0], '%.1f' % B.INSERT['M4']['chart'][1])}


def tables_md() -> str:
    """every size, hole and screw of one box as Markdown tables (B00_tables.md): the build guide's reference"""
    out = ['# Box: cut list, holes and screws (one box)', '',
           'Written by `box/box_drawings.py` from `box/box_layout.py`; do not edit by hand. All sizes in mm. Each panel\'s holes are '
           'measured from two of its own edges, as on its drawing (B02 to B06, with B03b and B04b for the inner faces of the bottom '
           'and the baffle). "through" = drilled right through; a number = depth from the face named. The left side panel '
           'mirrors the right one front to back, without the hatch; both are measured from their own front and bottom edges. Box outer %g x %g x %g (W x D x H), '
           'inside %g x %g x %g.' % (B.W, B.D, B.H, B.IW, B.ID, B.IH), '',
           'Threaded inserts (%s): the holes for them, Ø%s (M3 x 8) and Ø%s (M4 x 10), are starting sizes from Accu-Components\' '
           'chart for comparable inserts (%s-%s and %s-%s), not the seller\'s figure, which the listing does not give: try one in an '
           'off-cut first (docs/box-build.md, section 5) and drill what that test settles.' % (
               B.INSERT_MAKE, fmt(B.INSERT['M3']['hole_d']), fmt(B.INSERT['M4']['hole_d']), '%.1f' % B.INSERT['M3']['chart'][0],
               '%.1f' % B.INSERT['M3']['chart'][1], '%.1f' % B.INSERT['M4']['chart'][0], '%.1f' % B.INSERT['M4']['chart'][1]), '',
           '## Cut list', '', '| part | qty | size | thickness | notes |', '|---|---|---|---|---|']
    for part, q, a_, b_, t, n in B.cut_list():
        out.append('| %s | %d | %s x %s | %s | %s |' % (part, q, fmt(a_), fmt(b_), fmt(t), n))
    for panel, face, sheet, lu, lv in PANEL_VIEWS:
        items = []
        for h in holes_for(panel, face):
            if panel in ('top', 'bottom', 'baffle') or h.face == face or not h.depth:
                if panel == 'back' and h.face != face:
                    continue
                u, v = view_uv(h.panel, h.x, h.y, h.z, face)
                items.append((h, u, v))
        items.sort(key=lambda t: (-t[0].d, t[2], t[1]))
        out += ['', '## %s, %s face (drawing %s)' % (panel.replace('_', ' '), face, sheet), '',
                'u %s; v %s.' % (lu, lv)] + (['', SHEET_NOTES[sheet]] if sheet in SHEET_NOTES else []) + \
               ['', '| # | what | Ø | depth | u | v |', '|---|---|---|---|---|---|']
        for i, (h, u, v) in enumerate(items):
            out.append('| %d | %s | %s | %s | %s | %s |' % (i + 1, h.what, fmt(h.d), 'through' if not h.depth else fmt(h.depth), fmt(u), fmt(v)))
        if face == 'outer':
            at = lambda sc: ', '.join('(%s, %s)' % (fmt(u), fmt(v)) for u, v in sc)
            for kind in ('long', 'short'):
                sc = sorted(screws_on(panel, kind))
                if sc:
                    out += ['', '%s through this panel (%s): %d, at (u, v) %s.' % (
                        'Joint screws' if kind == 'long' else 'Shorter joint screws', screw_text(kind), len(sc), at(sc))]
    out += ['', '## Hatch in the right side (drawings B06r and B06l)', '',
            'u from the side\'s front edge, v from its bottom edge. The recess is in the outer face, %s deep; the opening goes through '
            'its floor; the ledge between them is %s wide and %s thick.' % (fmt(B.HATCH['recess_depth']), fmt(B.HATCH['ledge']), fmt(B.hatch_ledge_t())), '',
            '| what | size | corners | u0 | u1 | v0 | v1 |', '|---|---|---|---|---|---|---|']
    for what, label in (('recess', 'recess'), ('opening', 'opening'), ('lip', 'lid, its lip, %s thick' % fmt(B.hatch_lip_t())),
                        ('middle', 'lid, its middle, %s thick' % fmt(B.T))):
        u0, u1, v0, v1 = B.hatch_rect(what)
        out.append('| %s | %s x %s | R%s | %s | %s | %s | %s |' % ((label, fmt(u1 - u0), fmt(v1 - v0), fmt(B.hatch_corner_r(what))) + tuple(fmt(q) for q in (u0, u1, v0, v1))))
    l0, _, h0, _ = B.hatch_rect('lip')
    out += ['', 'The lid\'s %d screws, Ø%s countersunk Ø9, from the lid\'s own front and bottom edges: %s.' % (
        len(B.hatch_screws()), fmt(B.HATCH_SCREW['clearance']), ', '.join('(%s, %s)' % (fmt(u - l0), fmt(v - h0)) for u, v in sorted(B.hatch_screws())))]
    ww, wd = B.brace_window()
    v_front = B.Y0 + B.TB
    hx, hy = B.wire_hole_xy()
    out += ['', '## Brace, seen from above, front edge at the bottom (drawing B07)', '',
            'u from the left edge, v from the front edge, both of the brace (%s x %s). Rails %s, bars %s on the centre lines.' % (
                fmt(B.IW), fmt(B.ID), fmt(B.BRACE_RAIL), fmt(B.BRACE_BAR)), '',
            '| # | what | size | u0 | u1 | v0 | v1 |', '|---|---|---|---|---|---|---|']
    for i, (x0, x1, y0, y1) in enumerate(B.brace_windows()):
        out.append('| %d | window, corners R%s | %s x %s | %s | %s | %s | %s |' % (
            i + 1, fmt(B.BRACE_CORNER_R), fmt(ww), fmt(wd), fmt(x0 + B.IW / 2), fmt(x1 + B.IW / 2), fmt(y0 - v_front), fmt(y1 - v_front)))
    out.append('| 5 | wire hole, through the back rail (centre in u0, v0) | Ø%s | %s | | %s | |' % (fmt(B.WIRE_HOLE_D), fmt(hx + B.IW / 2), fmt(hy - v_front)))
    n = B.screw_count()
    c = B.insert_count()
    out += ['', '## Totals', '', '- %s: %d per box.' % (B.SCREW['size'], n['long']),
            '- %s: %d per box, beside the hatch.' % (B.SCREW_SHORT['size'], n['short']),
            '- %s: %d per box, the hatch lid\'s.' % (B.HATCH_SCREW['size'], len(B.hatch_screws())),
            '- Threaded inserts (%s): M3 x 8, %d per box (the board\'s feet); M4 x 10, about %d per box (the hatch\'s %d, Rw\'s '
            'plate %d, the cable-tie mounts about %d).' % (B.INSERT_MAKE, c['M3']['total'], c['M4']['total'], c['M4']['hatch'],
                                                           c['M4']['plate'], c['M4']['tie_mounts']),
            '- M4 T-nuts: %d per box (woofer %d, radiators 2 x %d).' % (B.WOOFER_BOLTS + 2 * B.RAD_BOLTS, B.WOOFER_BOLTS, B.RAD_BOLTS), '']
    return '\n'.join(out)


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'B00_tables.md'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(tables_md())
    with PdfPages(os.path.join(OUT, 'box_drawings.pdf'), metadata={'CreationDate': None}) as pdf:   # no date: rebuilds match
        sheet_overview(pdf)
        cut_note = ('Hatched: the upper front corner cuts, %g mm legs, sawn on the glued box (docs/box-build.md, section 7); the panel is '
                    'cut square. Dashed: the backing blocks behind (2 x %g mm MDF, %g x %g, glued before the top).' % (
                        B.CUT_LEG, B.CUT_BLOCK['t'], B.CUT_BLOCK['size'], B.CUT_BLOCK['size']))

        def top_extra(ax):
            corner_cuts(ax, 'top')
            backing_blocks(ax, 'top')
        sheet_panel(pdf, 'B02 Top (the cap under the head)', 'top', B.W, B.D,
                    'Seen from above, front edge at the bottom. The four stud inserts are drilled through the head\'s CH_DrillGuide after '
                    'the box is glued (positions here to check); the cable hole Ø12 through, a printed guide glued on each face. ' + cut_note,
                    extra=top_extra, legend_u='from the left edge (seen from the front)', legend_v='from the front edge', file='B02_top')
        def foot_corners(x, y):
            """a foot's frame (box_layout foot_top_outline: +x outboard, +y towards the back) in the bottom's view (u, v)"""
            sx = 1 if x > 0 else -1
            return lambda pts: [view_uv('bottom', x + sx * px, y + py, B.ZB) for px, py in pts]

        def blocks(ax):
            c = B.CORNER_BLOCK['size']
            for (x, y), (bx, by) in zip(B.feet_xy(), B.corner_blocks_xy()):
                u, v = view_uv('bottom', bx, by, B.ZB)
                ax.add_patch(Rectangle((u - c / 2, v - c / 2), c, c, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8))
                to_view = foot_corners(x, y)
                for pad in B.foot_pocket_outlines():                  # the two gel pads: the beans, outboard of the bolt, past the side face
                    ax.add_patch(Polygon(to_view(pad), closed=True, facecolor='none', edgecolor=INK2, ls=':', lw=0.9, zorder=3))
                ax.add_patch(Polygon(to_view(B.foot_top_outline(B._is_front(y))), closed=True, facecolor='none', edgecolor=INK, lw=0.9, zorder=3))
            for u, v in ((B.from_left(x), B.from_front(y)) for x, y in B.feet_xy()):
                ax.plot([u], [v], marker='+', color=INK, ms=7, mew=0.8, zorder=5)
            # each bolt 32 from the faces it is nearest, each beans' outer end 20 past the side face, each pin 20 from its bolt
            fu, fv = B.FOOT_FROM_SIDE, B.FOOT_FROM_END
            for u0, u1 in ((0, fu), (B.W, B.W - fu)):
                dim(ax, (u0, fv), (u1, fv), 0, text=fmt(fu), side=-1 if u1 > u0 else 1, fs=7)
            for v0, v1 in ((0, fv), (B.D, B.D - fv)):
                dim(ax, (fu, v0), (fu, v1), 0, text=fmt(fv), side=-1 if v1 > v0 else 1, fs=7)
            reach, vv = B.FEET['reach'], B.from_front(B.feet_xy()[0][1]) + 36
            dim(ax, (0, vv), (-reach, vv), 0, text='%g' % reach, side=1, fs=7)
            dim(ax, (B.W, vv), (B.W + reach, vv), 0, text='%g' % reach, side=-1, fs=7)
            pin = B.FEET['pin_offset']
            dim(ax, (fu, fv), (fu, fv + pin), 9, text='%g' % pin, side=1, fs=7)
            dim(ax, (fu, B.D - fv), (fu, B.D - fv - pin), 9, text='%g' % pin, side=-1, fs=7)
            rows = {r[1]: r[3] for r in B.screw_rows() if r[0] == 'bottom'}
            listed = lambda ps: ', '.join(fmt(p) for p in ps[:-1]) + ' and ' + fmt(ps[-1])
            legend = ('Solid: each foot\'s top face, R%g, %g inside the front and back faces: a %g square in front, %g wide behind, %g past the side. Dotted: its two gel pads, the outer '
                      'ends %g past the side faces. Dashed: the corner blocks on the inner face (2 x %g mm MDF, %g x %g, glued). '
                      '+ = the bolt. Pins: %g behind the bolt on the front feet, %g in front of it on the back feet. x = the '
                      'bottom\'s screws: %g from the corners on the baffle and back rows, %s from the baffle\'s inner face on the side '
                      'rows, kept clear of the feet; the right row, purple, shorter and %s from the side face (chains outside the panel).' % (
                          B.FEET['top_r'], B.FOOT_FROM_END - B.FEET['top_side'] / 2, B.FEET['top_side'],
                          B.FEET['top_in_back'] + B.FEET['top_out_back'], B.FEET['top_out_back'] - B.FOOT_FROM_SIDE, B.FEET['reach'],
                          B.CORNER_BLOCK['t'], B.CORNER_BLOCK['size'], B.CORNER_BLOCK['size'], pin, pin, B.bottom_screw_keep(False),
                          listed(rows['side_left']), fmt(B.SCREW_SHORT['from_face'])))
            ax.text(B.W / 2, B.D / 2, textwrap.fill(legend, 52), ha='center', va='center', fontsize=7, color=INK2)
            xs = sorted({u for u, _ in screws_on('bottom') if 20 < u < B.W - 20})        # the baffle's and back's rows
            for a, b in zip([0] + xs, xs + [B.W]):
                dim(ax, (a, 0), (b, 0), 10, side=-1)
            for left in (True, False):                                                    # each side row, outside its own edge
                ys = sorted({v for u, v in screws_on('bottom') if (u < B.W / 2) == left and 20 < v < B.D - 20})
                for a, b in zip([0] + ys, ys + [B.D]):
                    dim(ax, (0, a) if left else (B.W, a), (0, b) if left else (B.W, b), 34, side=1 if left else -1)
        sheet_panel(pdf, 'B03 Bottom', 'bottom', B.W, B.D,
                    'Seen from above, through the panel (as from inside), the front edge at the bottom of the sheet; from below, where '
                    'the feet go on, left and right swap (every hole is symmetric left to right: only the purple screws, the right '
                    'side\'s, change sides). The four printed feet (box/build_feet.py), '
                    'each on two gel pads and held by one bolt in a zinc M8 E-nut %g long, flush; bolts %g from the front and back faces and '
                    '%g from the side faces, the pads reaching %g past the side faces. Glue the corner blocks on first, then drill: Ø%g x %g '
                    'deep (the bore past the E-nut, into the blocks), Ø%g x %g for the E-nut (test one in an off-cut first), and the '
                    'Ø%g x %g pin holes %g from each bolt (behind it on the front feet, in front of it on the back feet; steel dowel pins, '
                    '%s, glued into the feet first). Bolts %s x %g (back feet) and %s x %g (front feet) on %s washers, %g Nm. The %g deg '
                    'backward tilt is built into the feet: back %.2f mm, front %.2f mm.' % (
                        B.FEET['enut_l'], B.FOOT_FROM_END, B.FOOT_FROM_SIDE, B.FEET['reach'], B.FEET['bore_d'], B.FEET['bore_depth'],
                        B.FEET['enut_drill'], B.FEET['enut_l'], B.FEET['pin_hole_mdf_d'], B.FEET['pin_hole_mdf_depth'], B.FEET['pin_offset'],
                        B.FEET['pin'], B.FEET['bolt_back'], B.FEET['bolt_back_l'], B.FEET['bolt_front'], B.FEET['bolt_front_l'], B.FEET['washer'], B.FEET['torque_nm'],
                        B.TILT_DEG, B.foot_h(False), B.foot_h(True)),
                    extra=blocks, auto_dims=False, left_off=48, legend_u='from the left edge (seen from the front)', legend_v='from the front edge',
                    file='B03_bottom')

        def floor_extra(ax):
            c = B.CORNER_BLOCK['size']
            lo_u, hi_u, lo_v, hi_v = B.T, B.W - B.T, B.TB, B.D - B.T
            fe = hi_u - FELT_OFF_GLUE                                         # short of the right side, its glue land
            ax.add_patch(Polygon([(lo_u + c, lo_v), (hi_u - c, lo_v), (hi_u - c, lo_v + c), (fe, lo_v + c), (fe, hi_v - c),
                                  (hi_u - c, hi_v - c), (hi_u - c, hi_v), (lo_u + c, hi_v), (lo_u + c, hi_v - c), (lo_u, hi_v - c),
                                  (lo_u, lo_v + c), (lo_u + c, lo_v + c)], closed=True, facecolor='#e3ead6', edgecolor='none'))
            for bx, by in B.corner_blocks_xy():
                u, v = view_uv('bottom', bx, by, B.ZB)
                ax.add_patch(Rectangle((u - c / 2, v - c / 2), c, c, facecolor='#e0cfa8', edgecolor=INK, lw=0.9))
            bb = B.board_box()
            u0, v0 = view_uv('bottom', bb['x0'], bb['y0'], B.ZB)
            ax.add_patch(Rectangle((u0, v0), bb['x1'] - bb['x0'], bb['y1'] - bb['y0'], facecolor='none', edgecolor=INK, ls='--', lw=1.1))
            ax.text(B.W / 2, v0 + 205, 'dashed: the crossover board,\n%g x %g (outline), face up' % B.XBOARD['size'], ha='center', va='center',
                    fontsize=7.5, color=INK)
            ax.text(B.W / 2, v0 + 150, 'green: the floor\'s felt, between the blocks and\n%g short of the right side (the lining of\n'
                    'the box-build guide, section 9)' % FELT_OFF_GLUE, ha='center', va='center', fontsize=7, color=INK2)
            for x, y, on in B.board_feet():
                if on == 'floor':                                             # the felt is cut round each floor foot's tube
                    u, v = view_uv('bottom', x, y, B.ZB)
                    ax.add_patch(Circle((u, v), FELT_HOLE_D / 2, facecolor='white', edgecolor=INK2, ls='--', lw=0.9))
                    ax.text(u + (FELT_HOLE_D / 2 + 4) * (1 if x < 0 else -1), v - 14, 'felt hole Ø%g, or a\nnotch to the wall\n(tube Ø%g)' % (
                        FELT_HOLE_D, B.FOOT['tube_od']),
                            fontsize=6.5, color=INK2, va='top', ha='left' if x < 0 else 'right')
            (px0, py0, _), (px1, py1, _) = B.heat_sink_box()
            (qx0, qy0, _), (qx1, qy1, _) = B.rw_box()
            pu, pv = view_uv('bottom', px0, py0, B.ZB)
            ax.add_patch(Rectangle((pu, pv), px1 - px0, py1 - py0, facecolor=INK2, edgecolor=INK, lw=0.6, zorder=4))
            qu, qv = view_uv('bottom', qx0, qy0, B.ZB)
            ax.add_patch(Rectangle((qu, qv), qx1 - qx0, qy1 - qy0, facecolor='#999999', edgecolor=INK, lw=0.6, zorder=4))
            dim(ax, (B.W / 2, qv + (qy1 - qy0)), (B.W / 2, v0), 0, text=fmt(v0 - (qv + qy1 - qy0)), side=-1, fs=7)
            ax.text(B.W / 2, B.TB / 2, "the baffle (22): Rw's heat sink stands on its inner face (dark, %g x %g), above the board; Rw on its back" % (
                B.HEATSINK['w'], B.HEATSINK['t']), ha='center', va='center', fontsize=7, color=INK2)
            # chains: from the left edge to the board and its feet; from the front face to the plate, the board and its feet
            bu = [0, bb['x0'] + B.W / 2, bb['x0'] + B.W / 2 + B.FOOT['inset'], bb['x1'] + B.W / 2 - B.FOOT['inset'], bb['x1'] + B.W / 2, B.W]
            for a, b in zip(bu, bu[1:]):
                dim(ax, (a, 0), (b, 0), 10, side=-1)
            fy = [y for _, y, _ in B.board_feet()]
            bv = sorted({0, B.TB, v0, v0 + B.FOOT['inset'], B.from_front(fy[4]), v0 + bb['y1'] - bb['y0'] - B.FOOT['inset'],
                         v0 + bb['y1'] - bb['y0'], B.D - B.T, B.D})
            for a, b in zip(bv, bv[1:]):
                dim(ax, (0, a), (0, b), 10, side=1)
        sheet_panel(pdf, 'B03b Bottom, inner face (the floor)', 'bottom', B.W, B.D,
                    'Seen from above, the front at the bottom of the sheet. The corner blocks (60 x 60, 2 x 19 mm) are glued in the four '
                    'corners; the crossover board lies on them, %g behind the baffle\'s inner face and %g in front of the back\'s, centred '
                    'across, on six grommet feet: four over the blocks, %g in from the board\'s corners, and two on the floor at mid-length, '
                    'their tubes %g longer. Rw\'s plate stands on the baffle; Rw\'s top is %g from the board\'s front edge.' % (
                        B.XBOARD['front_from_baffle'], B.D - B.T - B.from_front(B.board_box()['y1']), B.FOOT['inset'], B.BLOCKS_H,
                        B.board_box()['y0'] - B.rw_box()[1][1]),
                    extra=floor_extra, face='inner', with_screws=False, auto_dims=False, notes=SHEET_NOTES['B03b'],
                    legend_u='from the left edge (seen from above)', legend_v='from the front edge', file='B03b_bottom_inner')

        def frame(ax):
            u, v = view_uv('baffle', B.WOOFER_X, 0, B.WOOFER_Z)
            ax.add_patch(Circle((u, v), B.WOOFER_FRAME_D / 2, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8))
            ax.add_patch(Circle((u, v), B.WOOFER_BOLT_PCD / 2, facecolor='none', edgecolor=HOLE, ls=':', lw=0.6))
            for z in [b for _, a, b in B.braces()]:
                zv = z - (B.ZB + B.T)
                ax.plot([B.T, B.W - B.T], [zv + B.BRACE_T, zv + B.BRACE_T], color=HIDDEN, ls='--', lw=0.6)
                ax.plot([B.T, B.W - B.T], [zv, zv], color=HIDDEN, ls='--', lw=0.6)
            ax.plot([B.T, B.T], [0, B.IH], color=HIDDEN, ls='--', lw=0.6)
            ax.plot([B.W - B.T, B.W - B.T], [0, B.IH], color=HIDDEN, ls='--', lw=0.6)
            corner_cuts(ax, 'baffle')
            backing_blocks(ax, 'baffle')
        sheet_panel(pdf, 'B04 Baffle (22 mm)', 'baffle', B.W, B.IH,
                    'Seen from the front. It sits between the caps and covers the sides\' front edges (dashed: the sides and the braces '
                    'behind it). Woofer turned %s deg: no screw on the level line. T-nuts pressed in from behind before assembly. ' % fmt(B.WOOFER_BOLT_ROT)
                    + cut_note, extra=frame, legend_u='from the left edge (seen from the front)', legend_v='from the bottom edge', file='B04_baffle')

        def baffle_inner_extra(ax):
            (px0, _, pz0), (px1, _, pz1) = B.heat_sink_box()
            (qx0, _, qz0), (qx1, _, qz1) = B.rw_box()
            u0, v0 = view_uv('baffle', px0, 0, pz0)
            u1, v1 = view_uv('baffle', px1, 0, pz1)
            ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, facecolor='#cfd8dc', edgecolor=INK, lw=1.1, alpha=0.85))
            ax.text((u0 + u1) / 2, v1 - 3, 'finned heat sink %g x %g x %g, fins upright' % (
                B.HEATSINK['w'], B.HEATSINK['h'], B.HEATSINK['t']), ha='center', va='top', fontsize=7, color=INK)
            qu0, qv0 = view_uv('baffle', qx0, 0, qz0)
            qu1, qv1 = view_uv('baffle', qx1, 0, qz1)
            ax.add_patch(Rectangle((qu0, qv0), qu1 - qu0, qv1 - qv0, facecolor='none', edgecolor=INK2, ls=':', lw=0.9))
            ax.text((qu0 + qu1) / 2, (qv0 + qv1) / 2 - 3, 'Rw, %g x %g, on its base' % (B.rw_size()['l'], B.rw_size()['w']),
                    ha='center', va='bottom', fontsize=6.5, color=INK2)
            c = B.CORNER_BLOCK['size']
            for bx, by in B.corner_blocks_xy():
                if by < B.Y0 + B.D / 2:                                      # the front blocks, on the floor under the plate's level
                    u, _ = view_uv('baffle', bx, 0, B.ZB)
                    ax.add_patch(Rectangle((u - c / 2, 0), c, B.BLOCKS_H, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8))
            ax.text(B.W / 2, B.BLOCKS_H / 2, 'the front corner blocks, dashed (%g high)' % B.BLOCKS_H, ha='center', va='center',
                    fontsize=6.5, color=INK2)
            for z, lab in ((b, 'lower brace, underside') for _, a, b in B.braces()[1:]):
                zv = z - (B.ZB + B.T)
                ax.plot([B.T, B.W - B.T], [zv, zv], color=HIDDEN, ls='--', lw=0.8)
                ax.text(B.T + 4, zv + 3, '%s %s' % (lab, fmt(zv)), fontsize=6.5, color=INK2)
            ax.plot([B.T, B.T], [0, 230], color=HIDDEN, ls='--', lw=0.6)
            ax.plot([B.W - B.T, B.W - B.T], [0, 230], color=HIDDEN, ls='--', lw=0.6)
            ax.text((u0 + u1) / 2, v0 - 28, 'inserts 1 to 4 (blue): set before the glue-up,\nmarked through the heat sink', fontsize=7, color=HOLE,
                    weight='bold', ha='center', va='center')
            # chains: across (the heat sink 55 from each side) and up (120 above the inner floor, 11.5 under the lower brace)
            bu = [0, u0, u1, B.W]
            for a, b in zip(bu, bu[1:]):
                dim(ax, (a, v0), (b, v0), 12, side=-1)
            zl = B.braces()[1][2] - (B.ZB + B.T)
            bv = [0, v0, v1, zl]
            for a, b in zip(bv, bv[1:]):
                dim(ax, (0, a), (0, b), 12, side=1)
        sheet_panel(pdf, 'B04b Baffle, inner face (the heat sink)', 'baffle', B.W, B.IH,
                    'Seen from inside (the lower part only; the holes are symmetric, so the numbers read as on B04). Rw\'s finned '
                    'heat sink, %g wide x %g tall x %g, centred across, %g to %g above the inner floor: over the front corner blocks '
                    '(%g) and the crossover board, under the lower brace. Its four M4 x 10 inserts (Ø%s x %s to start, %g in from its corners, or in the gap '
                    'between two fins nearest to that) are set on the bench before the glue-up, marked through the heat sink.' % (
                        B.HEATSINK['w'], B.HEATSINK['h'], B.HEATSINK['t'], B.HEATSINK['z0_above_floor'],
                        B.HEATSINK['z0_above_floor'] + B.HEATSINK['h'], B.BLOCKS_H, fmt(B.INSERT['M4']['hole_d']), fmt(B.insert_depth('M4')), 10),
                    extra=baffle_inner_extra, face='inner', with_screws=False, auto_dims=False, crop=230, notes=SHEET_NOTES['B04b'],
                    legend_u='from the left edge (as B04)', legend_v='from the bottom edge, the inner floor', file='B04b_baffle_inner')

        def back_extra(ax):
            for z in [b for _, a, b in B.braces()]:
                zv = z - (B.ZB + B.T)
                ax.plot([B.T, B.W - B.T], [zv + B.BRACE_T, zv + B.BRACE_T], color=HIDDEN, ls='--', lw=0.6)
                ax.plot([B.T, B.W - B.T], [zv, zv], color=HIDDEN, ls='--', lw=0.6)
        sheet_panel(pdf, 'B05 Back, outer face', 'back', B.W, B.IH,
                    'Seen from behind. Binding posts: red (+) on the right seen from behind. Dashed: the braces inside.',
                    extra=back_extra, face='outer', legend_u='from the left edge (seen from behind)', legend_v='from the bottom edge',
                    file='B05_back_outer')

        def side_extra(ax, side='side_left'):
            ry, rz = view_uv(side, 0, B.RADIATOR_Y, B.radiator_z())
            ax.add_patch(Circle((ry, rz), B.RAD_FRAME_D / 2, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8))
            ax.add_patch(Circle((ry, rz), B.RAD_BOLT_PCD / 2, facecolor='none', edgecolor=HOLE, ls=':', lw=0.6))
            for z in [b for _, a, b in B.braces()]:
                zv = z - (B.ZB + B.T)
                ax.add_patch(Rectangle((0, zv), B.ID, B.BRACE_T, facecolor=BRACE, edgecolor=HIDDEN, ls='--', lw=0.6, alpha=0.6))
            corner_cuts(ax, side)
            backing_blocks(ax, side)

        def right_extra(ax):
            side_extra(ax, 'side_right')
            for what in ('recess', 'opening'):
                u0, u1, v0, v1 = B.hatch_rect(what)
                rounded(ax, u0, v0, u1 - u0, v1 - v0, B.hatch_corner_r(what), facecolor='white' if what == 'opening' else 'none',
                        edgecolor=HATCH_INK, lw=1.2)
            u0, u1, v0, v1 = B.hatch_rect('recess')
            o0, o1, p0, p1 = B.hatch_rect('opening')
            ax.text((o0 + o1) / 2, p0 + 30, 'hatch: opening %s x %s, corners R%s\nin a recess %s x %s, %s deep\nboth routed through BX_HatchTemplate and its ring' % (
                fmt(o1 - o0), fmt(p1 - p0), fmt(B.HATCH['corner_r']), fmt(u1 - u0), fmt(v1 - v0), fmt(B.HATCH['recess_depth'])),
                ha='center', va='center', fontsize=7.5, color=HATCH_INK, zorder=6, bbox=dict(facecolor='white', edgecolor='none', pad=1.5))
            for a, b in ((0, u0), (u0, o0), (o0, o1), (o1, u1), (u1, B.ID)):
                dim(ax, (a, 0), (b, 0), 9, side=-1, fs=6)
            for a, b in ((0, v0), (v0, p0), (p0, p1), (p1, v1)):
                dim(ax, (B.ID, a), (B.ID, b), 10, side=-1, fs=6)
            # the joints' screws beside it, in the side's edges: their pilots (dashed)
            t = {q.name: q.t for q in B.panels()}
            for th, into, _, pos in B.screw_rows():
                for p in pos:
                    if B.screw_short(th, into, p):
                        n = B.SCREW_SHORT['l'] - t[th]
                        box_ = dict(baffle=(0, p - 2, n, 4), back=(B.ID - n, p - 2, n, 4), bottom=(p - 2, 0, 4, n))[th]
                        ax.add_patch(Rectangle(box_[:2], *box_[2:], facecolor='none', edgecolor=HATCH_INK, ls='--', lw=0.7))
        sheet_panel(pdf, 'B06 Left side panel', 'side_left', B.ID, B.IH,
                    'Drawn with its front edge on the left, that is, seen from inside; the radiator\'s recess is in the other, outer face. Its inner face '
                    'carries only the braces\' glue strips (shaded). ' + cut_note,
                    extra=side_extra, face='outer', with_screws=True, legend_u='from the front edge', legend_v='from the bottom edge',
                    file='B06_side_left')
        sheet_panel(pdf, 'B06r Right side panel, with the hatch', 'side_right', B.ID, B.IH,
                    'Seen from outside. As the left side, mirrored front to back, plus the hatch beside the crossover (purple): a recess for the '
                    'lid (B06l), an opening through its floor, and ten inserts in the ledge between them. ' + cut_note,
                    extra=right_extra, face='outer', with_screws=True, legend_u='from the front edge', legend_v='from the bottom edge',
                    file='B06r_side_right')
        sheet_lid(pdf)
        sheet_brace(pdf)
        sheet_cutting(pdf)


if __name__ == '__main__':
    main()
    print('written:', sorted(os.listdir(OUT)))
