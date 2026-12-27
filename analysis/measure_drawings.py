"""Measure the drivers' side-view drawings from their data-sheet PDFs (woofer and the SICA coax).

Each sheet's side view is a vector drawing with printed dimensions. This script renders it at a fixed
resolution, finds the drawn edges along fixed scan lines, sets the scale from two printed dimensions,
and reports where the motor's top plate sits behind the driver's front (the mounting flange's front
face). The middle of the top plate is used as the acoustic centre: Elliott, "Acoustic Centre Offset",
Elliott Sound Products, https://www.sound-au.com/articles/ac-offset.htm ("using the top plate of the
magnet assembly looks like a fair compromise"; his measured 120 mm driver: 28.5 mm against 27 mm from
the top plate).

Prior art checked: PyMuPDF (installed) renders the page; the edge search is a few lines of numpy. No
vector-path parsing was needed because the drawings are clean line art.

Run:  python analysis/measure_drawings.py   ->  analysis/driver_depths.json
"""
import json
import os

import numpy as np
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DPI = 500


def render(pdf, clip_frac):
    """Render a region of page 1, given as fractions of the page (x0, y0, x1, y1), to a boolean ink mask."""
    page = pymupdf.open(os.path.join(ROOT, 'datasheets', pdf))[0]
    r = page.rect
    clip = pymupdf.Rect(r.width * clip_frac[0], r.height * clip_frac[1], r.width * clip_frac[2], r.height * clip_frac[3])
    pix = page.get_pixmap(dpi=DPI, clip=clip, colorspace=pymupdf.csGRAY)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    return img < 160


def lines(profile):
    """Centres of the dark runs along one scan line (each run is one drawn line)."""
    idx = np.where(profile)[0]
    if len(idx) == 0:
        return []
    runs, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i != prev + 1:
            runs.append((start + prev) / 2.0)
            start = i
        prev = i
    runs.append((start + prev) / 2.0)
    return runs


def sb23():
    """SB Acoustics SB23NRXS45-4, REV.1 (30.04.2026): side view, driver axis horizontal, front to the left."""
    ink = render('SB23NRXS45-4_sbacoustics.pdf', (0.74, 0.08, 0.97, 0.32))
    dim_row = lines(ink[140, :])          # the 92.4 dimension's two extension lines cross this row
    x_front_ref, x_back = dim_row[0], dim_row[-1]
    px_per_mm = (x_back - x_front_ref) / 92.4
    row = lines(ink[700, :])              # a row through the motor, above the centre line
    # on this row, left to right: dimension line, surround's front, flange front, flange back, ..., top plate front,
    # top plate | magnet, magnet | back plate, back-plate step, back face, then the Ø120 and Ø205 dimension lines
    flange_front, flange_back = row[2], row[3]
    # between the flange and the back face the last four lines are: top plate front, top plate | magnet,
    # magnet | back plate, back plate's chamfer step (the back face itself lies on the dimension's extension line)
    inner = [v for v in row if flange_back + 5 < v < x_back - 2]
    tp_front, tp_back, mag_back = inner[-4], inner[-3], inner[-2]
    mm = lambda px: px / px_per_mm
    out = {
        'source': 'datasheets/SB23NRXS45-4_sbacoustics.pdf (SB Acoustics, REV.1 30.04.2026, preliminary data)',
        'px_per_mm': round(px_per_mm, 3),
        'flange_thickness_mm': round(mm(flange_back - flange_front), 2),
        'surround_ahead_of_flange_mm': round(mm(flange_front - x_front_ref), 2),
        'flange_front_to_back_face_mm': round(mm(x_back - flange_front), 2),
        'top_plate_mm_behind_flange_front': [round(mm(tp_front - flange_front), 2), round(mm(tp_back - flange_front), 2)],
        'top_plate_thickness_mm': round(mm(tp_back - tp_front), 2),
        'magnet_thickness_mm': round(mm(mag_back - tp_back), 2),
        'acoustic_centre_mm_behind_flange_front': round(mm((tp_front + tp_back) / 2 - flange_front), 2),
        'printed_checks': {'flange 8.5': round(mm(flange_back - flange_front), 2),
                           'flange back to back face 80.7': round(mm(x_back - flange_back), 2),
                           'air gap height 6 (= top plate)': round(mm(tp_back - tp_front), 2)},
    }
    return out


# From SB's 3D model (SB23MFCL45.step, read as text: circles of the surfaces of revolution, y from the motor's back;
# sb23mfcl45_4/SOURCES.md): magnets 10.1 to 50.1 (r 65), top plate 50.1 to 58.2 (r 61; the sheet's air gap is 8 mm), the
# flange 122.2 to 130.7. The same reading of the SB23CACS45-4's model gives 56.2, against 55.28 from its drawing above.
MFCL = dict(top_plate_y=(50.1, 58.2), flange_y=(122.2, 130.7))


def mfcl():
    front = MFCL['flange_y'][1]
    a, b = (round(front - y, 2) for y in reversed(MFCL['top_plate_y']))
    return {'source': "SB's 3D model SB23MFCL45.step (analysis/sb23mfcl45_4/SOURCES.md)",
            'flange_thickness_mm': round(front - MFCL['flange_y'][0], 2), 'flange_front_to_back_face_mm': round(front, 2),
            'top_plate_mm_behind_flange_front': [a, b], 'top_plate_thickness_mm': round(b - a, 2),
            'acoustic_centre_mm_behind_flange_front': round((a + b) / 2, 2),
            'printed_checks': {'flange 8.5': round(front - MFCL['flange_y'][0], 2), 'flange back to back face 122.1': MFCL['flange_y'][0],
                               'air gap height 8 (= top plate)': round(b - a, 2)}}


SICA_SHEETS = {
    # code: (pdf, printed total depth, column of that dimension's extension lines, printed flange front to motor, model)
    'Z002810': ('Sica_Z002810_2023.pdf', 73.5, 1100, 39.0, '5,5 C 1,5 CP'),
}


def sica(code='Z002810'):
    """SICA coax side view (sheet dated 14/12/23), driver axis vertical, front at the top."""
    pdf, total, col, motor_dim, model = SICA_SHEETS[code]
    ink = render(pdf, (0.13, 0.49, 0.47, 0.59))
    right = lines(ink[:, col])            # the total depth's two extension lines (from the very top to the back)
    y_top_ref, y_back = right[0], right[1]
    px_per_mm = (y_back - y_top_ref) / total
    left = lines(ink[:, 160])             # the flange-to-motor and motor dimensions' extension lines: flange front, motor front, back
    flange_front, motor_front = left[0], left[1]
    motor = [200 + v for v in lines(ink[200:420, 500])]   # a column through the motor, left of the centre
    # a basket line just above the motor; then front plate front, front plate | magnet, magnet | back plate, back
    m0 = min(motor, key=lambda v: abs(v - motor_front))
    after = [v for v in motor if v > m0 + 3]
    plate1, mag1, back = after[0], after[1], after[2]
    mm = lambda px: px / px_per_mm
    out = {
        'source': 'datasheets/%s (SICA %s, sheet dated 14/12/23)' % (pdf, model),
        'px_per_mm': round(px_per_mm, 3),
        'motor_front_mm_behind_flange_front': round(mm(m0 - flange_front), 2),
        'front_plate_mm_behind_flange_front': [round(mm(m0 - flange_front), 2), round(mm(plate1 - flange_front), 2)],
        'front_plate_thickness_mm': round(mm(plate1 - m0), 2),
        'magnet_thickness_mm': round(mm(mag1 - plate1), 2),
        'back_plate_thickness_mm': round(mm(back - mag1), 2),
        'acoustic_centre_mm_behind_flange_front': round(mm((m0 + plate1) / 2 - flange_front), 2),
        'acoustic_centre_if_plate_is_gap_depth_5mm': round(mm(m0 - flange_front) + 2.5, 2),
        'printed_checks': {'motor height 34.0': round(mm(back - m0), 2),
                           'flange front to motor %.1f' % motor_dim: round(mm(m0 - flange_front), 2),
                           'very top to flange front 0.5': round(mm(flange_front - y_top_ref), 2)},
        'note': ('the front plate is drawn %.1f mm thick while the sheet gives a 5 mm magnetic gap depth; the centre '
                 'of the drawn plate and the centre of a 5 mm gap at the plate front differ by about %.1f mm'
                 % (mm(plate1 - m0), mm(plate1 - m0) / 2 - 2.5)),
    }
    return out


if __name__ == '__main__':
    res = {'method': 'acoustic centre = middle of the motor top plate (Elliott, ESP, ac-offset.htm)',
           'SB23MFCL45-4': mfcl(), 'SB23NRXS45-4': sb23(), 'Z002810_LF': sica('Z002810')}
    with open(os.path.join(HERE, 'driver_depths.json'), 'w') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
