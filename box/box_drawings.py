"""box_drawings.py - dimensioned drawings of the MDF box, from box_layout.py (no Blender).

Writes box/drawings/B01_overview.png ... B08_cutting_plan.png and box/drawings/box_drawings.pdf (all sheets). Every
dimension is in millimetres from a named edge of the panel drawn; each sheet has a table of every hole and cut-out.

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


def screws_on(panel):
    """the countersunk screws through this panel's face into the next panel's edge, as (u, v) in its outer view"""
    pts = []
    mid_t, mid_b = B.T / 2, B.TB / 2
    for through, into, along, pos in B.screw_rows():
        if through != panel and not (panel == 'side_right' and through == 'side_left'):
            continue
        if into.startswith('brace'):
            v = brace_mid_v(into)
            if panel == 'back':
                pts += [(B.W - B.T - p, v) for p in pos]            # seen from behind
            elif through == panel:
                pts += [(p, v) for p in pos]
            continue
        if panel in ('top', 'bottom'):
            if into == 'baffle':
                pts += [(p, mid_b) for p in pos]
            elif into == 'back':
                pts += [(p, B.D - mid_t) for p in pos]
            elif into == 'side_left':
                pts += [(mid_t, B.TB + p) for p in pos]
            else:
                pts += [(B.W - mid_t, B.TB + p) for p in pos]
        elif panel in ('baffle', 'back'):
            u = mid_t if into == 'side_left' else B.W - mid_t
            if panel == 'back':
                u = B.W - u                                  # seen from behind
            pts += [(u, p) for p in pos]
    return pts


# ------------------------------------------------------------------ sheets
def sheet_panel(pdf, name, panel, w, h, sub, extra=None, face='outer', with_screws=True, legend_v='from the bottom edge',
                legend_u='from the left edge', file=None):
    fig = plt.figure(figsize=(16.5, 11.7))
    title_block(fig, name, sub)
    ax = fig.add_axes([0.03, 0.06, 0.52, 0.84])
    pad = 45
    setup(ax, -pad - 30, w + pad, -pad - 10, h + pad)
    panel_rect(ax, w, h)
    items = []
    for hh in holes_for(panel, face):
        u, v = view_uv(hh.panel, hh.x, hh.y, hh.z, hh.face)
        items.append((hh, u, v))
    items.sort(key=lambda t: (-t[0].d, t[2], t[1]))
    for idx, (hh, u, v) in enumerate(items):
        kind = 'cutout' if 'cut-out' in hh.what else 'hole'
        mark(ax, u, v, hh.d, kind, str(idx + 1), hh.depth)
    if with_screws:
        for u, v in screws_on(panel):
            ax.plot([u], [v], marker='x', color=INK2, ms=4, mew=0.8)
    if extra:
        extra(ax)
    # overall size
    dim(ax, (0, 0), (w, 0), 22, side=-1)
    dim(ax, (0, 0), (0, h), 22, side=1)
    # each cut-out and big hole dimensioned from the reference edges
    k = 0
    for idx, (hh, u, v) in enumerate(items):
        if 'cut-out' in hh.what or hh.d >= 10:
            dim(ax, (0, v), (u, v), 0, text=fmt(u), side=1, fs=7)
            dim(ax, (u, 0), (u, v), 0, text=fmt(v), side=-1, fs=7)
            k += 1
    ax.text(-pad - 25, -pad + 5, 'reference corner (0, 0): %s, %s' % (legend_u, legend_v), fontsize=7.5, color=INK2)
    tax = fig.add_axes([0.57, 0.08, 0.42, 0.80])          # below a two-line description (B03)
    rows = table_rows(items)
    hole_table(tax, rows, ['#', 'what', 'Ø', 'depth', 'u', 'v'],
               'Holes and cut-outs (centres): u %s, v %s' % (legend_u, legend_v))
    if with_screws and screws_on(panel):
        sc = screws_on(panel)
        tax.text(0.0, 0.02, 'x = countersunk screw (%s; pilot Ø%g in the edge, Ø%g through this panel, countersunk), on the '
                 'middle of the receiving edge or brace: %d on this panel. They clamp the glue; fill and sand before painting.\n'
                 'Screw positions, %s / %s: %s' % (B.SCREW['size'], B.SCREW['pilot'], B.SCREW['clearance'], len(sc), legend_u,
                 legend_v, ', '.join('(%s, %s)' % (fmt(u), fmt(v)) for u, v in sorted(sc))), fontsize=6.5, color=INK2,
                 transform=tax.transAxes, wrap=True, va='bottom')
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, (file or name.split(' ')[0]) + '.png'), dpi=110)
    plt.close(fig)


def sheet_overview(pdf):
    fig = plt.figure(figsize=(16.5, 11.7))
    title_block(fig, 'B01 Overview', 'One box of the pair. Front, right side (from outside, front on the left), top, and a '
                'section through the middle seen from the right. Hidden parts dashed.')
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
    dim(ax, (0, 0), (B.W, 0), 22, side=-1)
    dim(ax, (0, 0), (0, B.H), 30, side=1)
    dim(ax, (B.W, wz), (B.W, B.H), 18, text=fmt(B.H - wz), side=1)
    ax.text(B.W / 2, wz - 8, 'woofer\ncut-out Ø%g' % B.WOOFER_CUTOUT_D, ha='center', va='top', fontsize=7, color=CUT)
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
    ax.add_patch(Circle((ry, rz), B.RAD_FRAME_D / 2, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8))
    for z in (u1, l1):
        ax.add_patch(Rectangle((B.TB, zz(z) - B.BRACE_T), B.ID, B.BRACE_T, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.7))
    for n in B.BOARDS:
        bb = B.board_box(n)
        ax.add_patch(Rectangle((B.from_front(bb['y_front']), zz(bb['z0'])), bb['y_back'] - bb['y_front'], bb['z1'] - bb['z0'],
                               facecolor='none', edgecolor=HIDDEN, ls=':', lw=0.8))
        ax.text(B.from_front(bb['y_front']) + 4, zz(bb['z1']) - 12, 'board %s' % n, fontsize=6.5, color=INK2)
    dim(ax, (0, 0), (B.D, 0), 22, side=-1)
    dim(ax, (0, rz), (ry, rz), 0, side=1, fs=7)
    dim(ax, (B.D, 0), (B.D, rz), 14, side=1, text=fmt(rz))
    dim(ax, (B.D, 0), (B.D, zz(l1)), 30, side=1, text=fmt(zz(l1)))
    dim(ax, (B.D, 0), (B.D, zz(u1)), 46, side=1, text=fmt(zz(u1)))
    ax.text(ry, rz - 8, 'radiator\ncut-out Ø%g' % B.RAD_CUTOUT_D, ha='center', va='top', fontsize=7, color=CUT)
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
    dim(ax, (0, 0), (B.W, 0), 18, side=-1)
    dim(ax, (0, 0), (0, B.D), 18, side=1)
    # section A-A through the middle, seen from the right (front on the left)
    ax = fig.add_axes([0.71, 0.06, 0.28, 0.86])
    setup(ax, -40, B.D + 50, -50, B.H + 60, 'Section through the middle (seen from the right)')
    for p in B.panels():
        if p.name.startswith('side'):
            continue
        ax.add_patch(Rectangle((B.from_front(p.y0), zz(p.z0)), p.dy, p.dz, facecolor='#e0cfa8', edgecolor=INK, lw=0.9))
    for z in (u1, l1):
        ww, wd = B.brace_window()
        ax.add_patch(Rectangle((B.TB, zz(z) - B.BRACE_T), B.BRACE_RAIL, B.BRACE_T, facecolor=BRACE, edgecolor=INK, lw=0.7))
        ax.add_patch(Rectangle((B.D - B.T - B.BRACE_RAIL, zz(z) - B.BRACE_T), B.BRACE_RAIL, B.BRACE_T, facecolor=BRACE, edgecolor=INK, lw=0.7))
    # woofer: flange, basket outline, motor
    wf = 0.0
    ax.add_patch(Rectangle((-B.WOOFER_FLANGE_T, wz - B.WOOFER_FRAME_D / 2), B.WOOFER_FLANGE_T, B.WOOFER_FRAME_D, facecolor='#bbbbbb', edgecolor=INK, lw=0.6))
    yb = B.WOOFER_BEHIND_FLANGE
    ax.add_patch(Rectangle((yb - sum(l for _, l in B.WOOFER_MOTOR), wz - 60), sum(l for _, l in B.WOOFER_MOTOR), 120, facecolor='#999999', edgecolor=INK, lw=0.6))
    ax.plot([0, yb - 31.2, yb - 31.2, 0], [wz + B.WOOFER_BASKET_R, wz + 45, wz - 45, wz - B.WOOFER_BASKET_R], color=INK2, lw=0.6)
    # board, feet, cable guide, posts
    for n in B.BOARDS:
        bb = B.board_box(n)
        ax.add_patch(Rectangle((B.from_front(bb['y_back']) - B.BOARD_FEET_STANDOFF - B.BOARD['t'], zz(bb['z0'])), B.BOARD['t'],
                               bb['z1'] - bb['z0'], facecolor='#7fb3d5', edgecolor=INK, lw=0.6))
        ax.add_patch(Rectangle((B.from_front(bb['y_front']), zz(bb['z0']) + 6), B.BOARD['parts_h'], bb['z1'] - bb['z0'] - 12,
                               facecolor='none', edgecolor=HIDDEN, ls=':', lw=0.7))
        ax.text(B.from_front(bb['y_back']) - B.BOARD_FEET_STANDOFF - 8, zz((bb['z0'] + bb['z1']) / 2), 'board %s' % n,
                rotation=90, ha='center', va='center', fontsize=6.5, color=INK2)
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
    ax.text(5, -35, 'Heights on the right: below the top face. Woofer centre %s below the top; radiators %s; braces (top faces) '
            '%s and %s.' % (fmt(B.H - wz), fmt(B.H - rz), fmt(B.H - zz(u1)), fmt(B.H - zz(l1))), fontsize=7, color=INK2, wrap=True)
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, 'B01_overview.png'), dpi=110)
    plt.close(fig)


def sheet_brace(pdf):
    fig = plt.figure(figsize=(16.5, 11.7))
    title_block(fig, 'B07 Brace (make 2 per box)', 'A window frame from one piece of %s mm MDF, glued to all four walls. Seen '
                'from above, the front edge (against the baffle) at the bottom.' % fmt(B.BRACE_T))
    ax = fig.add_axes([0.04, 0.08, 0.55, 0.82])
    w, d = B.IW, B.ID
    ww, wd = B.brace_window()
    setup(ax, -60, w + 60, -55, d + 40)
    panel_rect(ax, w, d)
    ax.add_patch(FancyBboxPatch((B.BRACE_RAIL + B.BRACE_CORNER_R, B.BRACE_RAIL + B.BRACE_CORNER_R), ww - 2 * B.BRACE_CORNER_R,
                                wd - 2 * B.BRACE_CORNER_R, boxstyle='round,pad=%g' % B.BRACE_CORNER_R, facecolor='white', edgecolor=CUT, lw=1.2))
    mark(ax, w / 2, d - B.BRACE_RAIL / 2, B.WIRE_HOLE_D, 'hole', '1')
    dim(ax, (0, 0), (w, 0), 22, side=-1)
    dim(ax, (0, 0), (0, d), 22, side=1)
    dim(ax, (B.BRACE_RAIL, B.BRACE_RAIL), (B.BRACE_RAIL + ww, B.BRACE_RAIL), 12, side=1, text='window %s' % fmt(ww))
    dim(ax, (B.BRACE_RAIL + ww, B.BRACE_RAIL), (B.BRACE_RAIL + ww, B.BRACE_RAIL + wd), 12, side=1, text='window %s' % fmt(wd))
    dim(ax, (0, B.BRACE_RAIL / 2), (B.BRACE_RAIL, B.BRACE_RAIL / 2), 0, side=1, text=fmt(B.BRACE_RAIL))
    dim(ax, (w / 2, d), (w / 2, d - B.BRACE_RAIL / 2), 0, side=1, text=fmt(B.BRACE_RAIL / 2), fs=6.5)
    ax.text(w / 2, -45, 'front edge (against the baffle)', ha='center', fontsize=8, color=INK2)
    ax.text(w / 2, d + 25, 'back edge (against the back panel)', ha='center', fontsize=8, color=INK2)
    (_, u1, _), (_, l1, _) = B.braces()
    tax = fig.add_axes([0.62, 0.1, 0.36, 0.78])
    rows = [['outer size', '%s x %s x %s' % (fmt(w), fmt(d), fmt(B.BRACE_T)), 'exactly the inside: rip on the same fence setting as the sides\' depth'],
            ['window', '%s x %s, corners R%s' % (fmt(ww), fmt(wd), fmt(B.BRACE_CORNER_R)), '%s %% open; rout with a 12 mm straight bit along clamped straight-edges, 3 passes' % fmt(100 * ww * wd / (w * d))],
            ['hole 1', 'Ø%s through, %s from the back edge, on the middle' % (fmt(B.WIRE_HOLE_D), fmt(B.BRACE_RAIL / 2)), 'the binding posts\' four wires, two to each board'],
            ['upper brace', 'top face %s below the box top (%s from the bottom face)' % (fmt(B.ZT - u1), fmt(u1 - B.ZB)),
             'a height of its own, not the woofer\'s: its cut-out ends %s above it' % fmt(B.WOOFER_Z - B.WOOFER_CUTOUT_D / 2 - u1)],
            ['lower brace', 'top face %s below the box top (%s from the bottom face)' % (fmt(B.ZT - l1), fmt(l1 - B.ZB)), 'just under the radiators\' keep-out'],
            ['fixing', 'glue on all four edges; 2 screws through each side and 2 through the back, %s from the brace\'s ends, at its mid-thickness' % fmt(B.SCREW['edge']),
             'none through the baffle (the show face): glue and clamp it. Screw positions: B05, B06']]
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
    setup(ax, -40, SW + 40, -120, SH + 40)
    ax.add_patch(Rectangle((0, 0), SW, SH, facecolor='#faf6ee', edgecolor=INK, lw=1.0))
    parts = cutting_layout()
    for name, x, y, w, h in parts:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=PANEL_FILL, edgecolor=INK, lw=0.9))
        ax.text(x + w / 2, y + h / 2, '%s\n%s x %s' % (name, fmt(w), fmt(h)), ha='center', va='center', fontsize=7.5, color=INK)
    nb, cb = 2 * len(B.CUT_BLOCKS) * B.CUT_BLOCK['layers'], B.CUT_BLOCK['size']
    ax.text(0, -60, 'Strip 1 (%s wide, ripped along the 2440 length): 4 sides and 2 backs. Strip 2 (%s wide): 4 caps and 4 braces.\n'
            'Off-cut %s wide: rip one %s strip from it and cross-cut 16 corner blocks %s x %s (about 1010 mm of it), rip one %s strip '
            'and cross-cut %d backing blocks %s x %s (about %s mm of it), and keep the rest for test pieces (the router jig, the '
            'T-nuts, the E-nuts, the guard sockets).' % (
                fmt(B.IH), fmt(B.D), fmt(SH - B.IH - B.D - 2 * KERF), fmt(B.CORNER_BLOCK['size']), fmt(B.CORNER_BLOCK['size']),
                fmt(B.CORNER_BLOCK['size']), fmt(cb), nb, fmt(cb), fmt(cb), fmt(5 * math.ceil(nb * (cb + KERF) / 5))),
            fontsize=8, color=INK2)
    ax.text(0, -125, 'Baffles: 2 x %s x %s from 22 mm MDF (one 1220 x 610 x 22 piece, or cut to size).' % (fmt(B.W), fmt(B.IH)),
            fontsize=8, color=INK2)
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, 'B08_cutting_plan.png'), dpi=110)
    plt.close(fig)


KERF = 3.2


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
    return out


PANEL_VIEWS = (('top', 'outer', 'B02', 'from the left edge (seen from the front)', 'from the front edge'),
               ('bottom', 'outer', 'B03', 'from the left edge (seen from the front)', 'from the front edge'),
               ('baffle', 'outer', 'B04', 'from the left edge (seen from the front)', 'from the bottom edge'),
               ('back', 'outer', 'B05', 'from the left edge (seen from behind)', 'from the bottom edge'),
               ('back', 'inner', 'B05b', 'from the left edge (seen from the front)', 'from the bottom edge'),
               ('side_right', 'outer', 'B06', 'from the front edge', 'from the bottom edge'),
               ('side_right', 'inner', 'B06b', 'from the front edge (as B06)', 'from the bottom edge'))


def tables_md() -> str:
    """every size, hole and screw of one box as Markdown tables (B00_tables.md): the build guide's reference"""
    out = ['# Box: cut list, holes and screws (one box)', '',
           'Written by `box/box_drawings.py` from `box/box_layout.py`; do not edit by hand. All sizes in mm. Each panel\'s holes are '
           'measured from two of its own edges, as on its drawing (B02-B06b). "through" = drilled right through; a number = depth '
           'from the face named. The left side panel is the right one mirrored front to back (its holes are symmetric, so the '
           'same numbers work); the heat sink pilots are on the right side only.', '',
           '## Cut list', '', '| part | qty | size | thickness | notes |', '|---|---|---|---|---|']
    for part, q, a_, b_, t, n in B.cut_list():
        out.append('| %s | %d | %s x %s | %s | %s |' % (part, q, fmt(a_), fmt(b_), fmt(t), n))
    for panel, face, sheet, lu, lv in PANEL_VIEWS:
        items = []
        for h in holes_for(panel, face if not (panel == 'side_right' and face == 'outer') else None):
            if panel == 'side_right' and face == 'outer' and h.face == 'inner':
                continue
            if panel in ('top', 'bottom', 'baffle') or h.face == face or not h.depth:
                if panel == 'back' and h.face != face:
                    continue
                u, v = view_uv(h.panel, h.x, h.y, h.z, face)
                items.append((h, u, v))
        items.sort(key=lambda t: (-t[0].d, t[2], t[1]))
        out += ['', '## %s, %s face (drawing %s)' % (panel.replace('_', ' '), face, sheet), '',
                'u %s; v %s.' % (lu, lv), '', '| # | what | Ø | depth | u | v |', '|---|---|---|---|---|---|']
        for i, (h, u, v) in enumerate(items):
            out.append('| %d | %s | %s | %s | %s | %s |' % (i + 1, h.what, fmt(h.d), 'through' if not h.depth else fmt(h.depth), fmt(u), fmt(v)))
        if face == 'outer':
            sc = sorted(screws_on(panel))
            if sc:
                out += ['', 'Screws through this panel (%s, pilot Ø%s in the edge, Ø%s through this panel, countersunk): %d, at (u, v) %s.' % (
                    B.SCREW['size'], fmt(B.SCREW['pilot']), fmt(B.SCREW['clearance']), len(sc), ', '.join('(%s, %s)' % (fmt(u), fmt(v)) for u, v in sc))]
    n = sum(len(r[3]) for r in B.screw_rows())
    out += ['', '## Totals', '', '- %s: %d per box.' % (B.SCREW['size'], n),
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
        def blocks(ax):
            c = B.CORNER_BLOCK['size']
            bean = B.L.bean_outline()                                 # straight side on y = 0, x centred; 24 wide, hollow side up
            half = B.FEET['pad_gap_ends'] / 2 + B.L.BEAN_W            # a foot's pads span 2 x BEAN_W + the gap: straight sides at +-31.25
            for (x, y), (bx, by) in zip(B.feet_xy(), B.corner_blocks_xy()):
                u, v = view_uv('bottom', bx, by, B.ZB)
                ax.add_patch(Rectangle((u - c / 2, v - c / 2), c, c, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8))
                # drawn in the box's own frame, looking along the bolt's axis (square to the bottom): the axis meets the foot's bottom
                # face over the E-nut, so the pads centre on (x, y); spec 5.2's 1.0 / 1.3 mm forward drift is a floor-plan effect only
                yc = y
                for sy in (-1, 1):                                    # front bean, back bean: straight sides out, hollow sides facing
                    pts = [view_uv('bottom', x + px, yc + sy * half - sy * py, B.ZB) for px, py in bean]
                    ax.add_patch(Polygon(pts, closed=True, facecolor='none', edgecolor=INK2, ls=':', lw=0.8))
            ax.text(B.W / 2, B.D / 2, 'dashed: the corner blocks on the inner face\n(2 x %g mm MDF, %g x %g, glued)\ndotted: the '
                    'two gel pads under each foot' % (B.CORNER_BLOCK['t'], c, c), ha='center', va='center', fontsize=7.5, color=INK2)
        sheet_panel(pdf, 'B03 Bottom', 'bottom', B.W, B.D,
                    'Seen from below (the same holes seen from inside: mirror left to right). The four printed feet (box/build_feet.py), '
                    'each on two gel pads and held by one bolt in a zinc M8 E-nut %g long, flush; centres %g mm from the side faces. '
                    'Glue the corner blocks on first, then drill: Ø%g x %g deep (the bore past the E-nut, into the blocks), Ø%g x %g for '
                    'the E-nut (test one in an off-cut first), and the Ø%g x %g pin holes %g behind each E-nut (steel dowel pins, '
                    '%s, glued into the feet first). Bolts %s x %g (back feet) and x %g (front feet) on %s washers, '
                    '%g Nm. The %g deg backward tilt is built into the feet: back %.2f mm, front %.2f mm.' % (
                        B.FEET['enut_l'], B.FOOT_FROM_SIDE, B.FEET['bore_d'], B.FEET['bore_depth'], B.FEET['enut_drill'],
                        B.FEET['enut_l'], B.FEET['pin_hole_mdf_d'], B.FEET['pin_hole_mdf_depth'], B.FEET['pin_offset'],
                        B.FEET['pin'], B.FEET['bolt'], B.FEET['bolt_back_l'], B.FEET['bolt_front_l'], B.FEET['washer'], B.FEET['torque_nm'],
                        B.TILT_DEG, B.foot_h(False), B.foot_h(True)),
                    extra=blocks, legend_u='from the left edge (seen from the front)', legend_v='from the front edge',
                    file='B03_bottom')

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

        def back_extra(ax):
            for z in [b for _, a, b in B.braces()]:
                zv = z - (B.ZB + B.T)
                ax.plot([B.T, B.W - B.T], [zv + B.BRACE_T, zv + B.BRACE_T], color=HIDDEN, ls='--', lw=0.6)
                ax.plot([B.T, B.W - B.T], [zv, zv], color=HIDDEN, ls='--', lw=0.6)
        sheet_panel(pdf, 'B05 Back, outer face', 'back', B.W, B.IH,
                    'Seen from behind. Binding posts: red (+) on the right seen from behind. Dashed: the braces inside.',
                    extra=back_extra, face='outer', legend_u='from the left edge (seen from behind)', legend_v='from the bottom edge',
                    file='B05_back_outer')

        def board_extra(ax):
            for n in B.BOARDS:
                bb = B.board_box(n)
                ax.add_patch(Rectangle((B.from_left(bb['x0']), bb['z0'] - (B.ZB + B.T)), bb['x1'] - bb['x0'], bb['z1'] - bb['z0'],
                                       facecolor='none', edgecolor=INK2, ls=':', lw=0.9))
                ax.text(B.from_left(bb['x0']) + 22, bb['z1'] - (B.ZB + B.T) - 12, 'board %s (%s), %g x %g: outline' % (
                    n, B.BOARDS[n]['title'].lower(), *B.BOARDS[n]['size']), fontsize=7, color=INK2)
            back_extra(ax)
        sheet_panel(pdf, 'B05b Back, inner face', 'back', B.W, B.IH,
                    'Seen from inside (from the front). The two crossover boards: each foot a 3.0 x 20 pan-head screw with an M3 washer, '
                    'through the board and its grommet into a Ø2 pilot 14 deep. Mark the pilots through the printed board\'s own foot '
                    'holes, the board held on the outline (check against these).',
                    extra=board_extra, face='inner', with_screws=False, legend_u='from the left edge (seen from the front)',
                    legend_v='from the bottom edge', file='B05b_back_inner')

        def side_extra(ax, face='outer'):
            ry, rz = view_uv('side_right', 0, B.RADIATOR_Y, B.radiator_z())
            ax.add_patch(Circle((ry, rz), B.RAD_FRAME_D / 2, facecolor='none', edgecolor=HIDDEN, ls='--', lw=0.8))
            ax.add_patch(Circle((ry, rz), B.RAD_BOLT_PCD / 2, facecolor='none', edgecolor=HOLE, ls=':', lw=0.6))
            for z in [b for _, a, b in B.braces()]:
                zv = z - (B.ZB + B.T)
                ax.add_patch(Rectangle((0, zv), B.ID, B.BRACE_T, facecolor=BRACE, edgecolor=HIDDEN, ls='--', lw=0.6, alpha=0.6))
            corner_cuts(ax, 'side_right', face)
            backing_blocks(ax, 'side_right', face)
        sheet_panel(pdf, 'B06 Side panel (make 2 per box; both the same)', 'side_right', B.ID, B.IH,
                    'Seen from outside of the right side. The left side is the same panel, mirrored front to back. The brace '
                    'glue strips (shaded) are on the inner face. The heat sink\'s 4 pilots: right side only, inner face (B06b). ' + cut_note,
                    extra=side_extra, face='outer', with_screws=True, legend_u='from the front edge', legend_v='from the bottom edge',
                    file='B06_side')
        sheet_panel(pdf, 'B06b Right side, inner face', 'side_right', B.ID, B.IH,
                    'The heat sink plate\'s four pilots, on the inner face of the right side only. Drawn like B06, with the front edge on '
                    'the left: measure each pilot from the front edge and the bottom edge, as the table gives. The 50 W resistor\'s '
                    'aluminium plate sits on four 10 mm spacers.',
                    extra=lambda ax: side_extra(ax, 'inner'), face='inner', with_screws=False, legend_u='from the front edge',
                    legend_v='from the bottom edge', file='B06b_side_right_inner')
        sheet_brace(pdf)
        sheet_cutting(pdf)


if __name__ == '__main__':
    main()
    print('written:', sorted(os.listdir(OUT)))
