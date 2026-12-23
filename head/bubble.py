"""bubble.py - the head's bubble: a 0.75-scale teardrop whose outside ends in a rounded tip, in pure Python (no bpy, no numpy).

Moved out of the build (BULB, bulb_r) and out of the drawing script analysis/revision_2026_12_22.py (make_bubble, rib_foot_on),
so the build, layout.py and the tests read one copy. The arithmetic is the drawing script's, unchanged: profile(1.0, keep=False)
is today's bubble. Coordinates are the head's: Y along the driver axis (front at -Y), radii from that axis, in millimetres.

Prior art checked: the build's own Catmull-Rom and the drawing script's teardrop, moved, not rewritten.
"""
import functools
import math

# bulb: inner radius knots (y, r), from the measured area profile of the old model
BULB = [(-87.5, 87.5), (-78.0, 90.6), (-59.5, 101.4), (-40.9, 116.9), (-22.4, 134.0), (-3.8, 148.6),
        (14.7, 157.4), (33.3, 159.1), (51.8, 156.4), (70.4, 150.6), (88.9, 142.5), (107.5, 132.4),
        (126.0, 121.7), (144.6, 111.0), (163.1, 101.6), (178.0, 93.5), (190.0, 88.3), (196.0, 87.5), (206.0, 87.5)]

S = 0.75                           # the bubble, scaled (the belly's outside stays inside the box's 260 mm width)
Y_ANCHOR = -87.5                   # the scaling holds the bulb's start behind the seat, on the axis
KEEP_R, Y_MOTOR_BACK = 75.0, -41.0  # round the driver the air keeps at least r 75 (motor r 51 + 24, basket r 56 + 19) to the motor's back
Y_TAPER = 144.6                    # the bulb's own knot where its straight taper starts
SLOPE = (101.6 - 121.7) / (163.1 - 126.0)   # the bulb's own slope at that knot: 28.5 deg off the axis
Y_TIP0 = Y_TAPER + 111.0 / -SLOPE  # where the unscaled taper would close to a point
SIN_A = math.sin(math.atan(-SLOPE))
# the tip (owner, 2026-12-22): the outside ends in a ball of radius R_TIP tangent to the taper (a spherically blunted cone); the
# inside ends in a 45-degree point WALL short of the outside's end, so the tail prints tip up without support and its wall is WALL
# or more everywhere
R_TIP = 20.0                       # a 40 mm ball, a table-tennis ball's size
WALL = 6.0
_OFFSET_STEPS = 24                 # the outside is the inside's offset by WALL, sampled in 1/24 WALL steps


def bulb_r(y):
    """Catmull-Rom through the bulb knots"""
    k = BULB
    if y <= k[0][0]:
        return k[0][1]
    if y >= k[-1][0]:
        return k[-1][1]
    for i in range(len(k) - 1):
        if k[i][0] <= y <= k[i + 1][0]:
            y0, r0 = k[i]; y1, r1 = k[i + 1]
            m0 = (k[i + 1][1] - k[i - 1][1]) / (k[i + 1][0] - k[i - 1][0]) if i > 0 else (r1 - r0) / (y1 - y0)
            m1 = (k[i + 2][1] - k[i][1]) / (k[i + 2][0] - k[i][0]) if i + 2 < len(k) else (r1 - r0) / (y1 - y0)
            h = y1 - y0; t = (y - y0) / h
            return ((2 * t ** 3 - 3 * t ** 2 + 1) * r0 + (t ** 3 - 2 * t ** 2 + t) * h * m0 +
                    (-2 * t ** 3 + 3 * t ** 2) * r1 + (t ** 3 - t ** 2) * h * m1)
    return k[-1][1]


def td_r(y):
    """the unscaled teardrop: the bulb up to its taper, then its straight taper to a point"""
    return bulb_r(y) if y <= Y_TAPER else max(0.0, 111.0 + SLOPE * (y - Y_TAPER))


def tip(s=S):
    """the numbers of the tip at scale s: the outside's taper would close at apex_out_y; the ball of radius R_TIP centred on the
    axis at ball_centre_y meets the taper at tangent_y and ends at outer_tip_y; the inside ends WALL short of that"""
    apex_out = Y_ANCHOR + s * (Y_TIP0 - Y_ANCHOR) + WALL / SIN_A
    yc = apex_out - R_TIP / SIN_A
    return dict(apex_out_y=apex_out, ball_centre_y=yc, tangent_y=yc + R_TIP * SIN_A,
                outer_tip_y=yc + R_TIP, inner_end_y=yc + R_TIP - WALL)


def profile(s=S, keep=True):
    """(inner_r, outer_r, inner_end_y, outer_tip_y) at scale s: the inner and outer radius along Y, the inside's end and the
    outside's end. keep: the air keeps at least r KEEP_R round the driver, back to the motor's back"""
    t = tip(s)
    yc, y_tan, end_in, tip_out = t['ball_centre_y'], t['tangent_y'], t['inner_end_y'], t['outer_tip_y']

    def rin_taper(y):
        r = s * td_r(Y_ANCHOR + (y - Y_ANCHOR) / s)
        return max(r, KEEP_R) if keep and y <= Y_MOTOR_BACK else r

    def rin(y):
        return max(0.0, min(rin_taper(y), end_in - y))

    def rout(y):
        if y >= y_tan:
            return math.sqrt(max(R_TIP ** 2 - (y - yc) ** 2, 0.0))
        n = _OFFSET_STEPS
        return max(rin_taper(y + WALL * j / n) + math.sqrt(max(WALL ** 2 - (WALL * j / n) ** 2, 0.0)) for j in range(-n, n + 1))
    return rin, rout, end_in, tip_out


inner_r, outer_r = profile()[:2]


@functools.lru_cache(maxsize=None)
def belly(step=0.1):
    """(y, r): the bubble's widest outside, the largest outer_r from Y_ANCHOR to the outside's tip on a step grid. The box width's
    check (layout.box_width_problems) and the build's report read it: Y 0.3, r 125.367 at scale 0.75"""
    n = int((tip()['outer_tip_y'] - Y_ANCHOR) / step)
    return max(((Y_ANCHOR + step * i, outer_r(Y_ANCHOR + step * i)) for i in range(n + 1)), key=lambda c: c[1])


def rib_foot(rib0=(-14.1, 125.9)):
    """the rib's apex slides along its own 45-degree line (y + r = const) until it lies on the bubble's outside: on each
    petal's middle the rib keeps its surface; it only runs on to the smaller bulb. rib0: today's (y, r)"""
    c = rib0[0] + rib0[1]
    i = 0
    while True:
        y = -80.0 + 0.25 * i
        if outer_r(y) >= c - y:
            return (float(y), float(c - y))
        i += 1
        if y > 120.0:
            raise ValueError('the rib line y + r = %.1f never meets the bubble between Y -80 and 120' % c)
