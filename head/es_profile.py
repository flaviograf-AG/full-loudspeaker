# Forked from printed-transmission-line-speaker/es_profile.py @ 7afe734 (MIT); the driver's numbers are the SICA 5.5's (2026-12-19).
"""es_profile.py - the driver's numbers and the ring over its screws, in one place.

The build (build_closed_head.py), its checks (analysis/), q_profile.py (the front) and the sound simulation read them from here, so
a change of the driver's numbers is one edit in this file.

Until 2026-12-24 this module also held the ES curve ("spiral exponential") that rose from the cone's line to the flower's petal
tips. The Q head (docs/superpowers/specs/2026-12-24-q-head-design.md, section 2) replaced it: the ring over the driver's screws
is flat on its face, at the cone's line at the frame's top edge (z_start, 3.065 mm with the present estimate), and the head's
front (q_profile.py) runs on flat from the seam to r 90 before it rolls back. The ring's height is q_profile.z_ring(): the
larger of z_start and the screw pocket's depth plus COVER_MIN.

Decisions of 2026-12-17 and 2026-12-19 that still hold (owner: the coax is the SICA 5.5 C 1.5 CP, Z002810; its cone exit angle 23
degrees, "23"):
  - the ring starts on the cone's own line, at the top edge of the driver's frame (r_s); from r_s to the seam (r_s + 20) it is a
    separate part over the driver's frame, which hides its screws; beyond the seam it is the head's own surface;
  - estimates until a real 5.5 is measured with a profile gauge (TL v2's docs/assembly.md, 'measure the driver'):
    the frame's top edge at r_s = 61.5 (12.5 mm inside the flange's edge); the cone's edge at r 42.5, 5 mm behind the
    flange front; its exit angle 23 degrees, the owner's figure (no SICA source gives one).
  - checked 2026-12-24 against SICA's own front photo of the 5.5 (product page, Z002810-4.jpg, scaled to the Ø148
    flange): cone to r 42.5-43, surround r 43-57.5, clamp ring r 58-63.5, flange r 64-74. The cone's edge stands, and
    r_s falls on the clamp ring, 4 mm outside the surround; Sd 78.5 cm2 (r 50.0) is the cone and half the surround.

Prior art checked: Geddes' rule for waveguides (start at the driver's exit angle; a break in slope diffracts): the ring starts on
the cone's line.
"""
import math

# the driver, mm: SICA 5.5 C 1.5 CP (Z002810), sheet dated 14/12/23: flange Ø148 x 6.0, 6 holes on Ø138
CONE_EDGE = (42.5, -5.0)          # (r, height) of the cone's outer edge: estimate (see above)
CONE_SLOPE = math.tan(math.radians(23.0))   # the cone's slope there: 23 degrees (owner, 2026-12-19), estimate
SCREW = dict(d=8.0, h=1.5)        # M4 low head, NBK SSHS-M4 (catalogue: head 8 x 1.5): the owner's, 2026-12-19
HOLE_PCR = 138.0 / 2              # the 6 screws' circle (SICA's drawing; its web page says 139)
# the ring
R_S = 74.0 - 12.5                 # its inner edge: the frame's top edge (estimate, see above)
R_SEAM = R_S + 20.0               # ring | head: the ring 20 mm wide
LEDGE_R0 = 148.0 / 2 + 0.5        # the head's ledge under the ring runs from here (the recess edge) to R_SEAM
POCKET = dict(d=SCREW['d'] + 0.3, depth=SCREW['h'] + 0.3)   # over each screw head, in the ring's back: 0.3 mm play
COVER_MIN = 1.2                   # least plastic over a pocket, square to the surface
BACK_CHAMFER = 0.4                # 45-degree chamfer on every edge of the ring's back: the first layers spread on the bed
LIP_WALL_MIN = 0.9                # least plastic between a pocket and the inner lip: two printed lines


def z_start():
    """the cone's line at R_S"""
    return CONE_EDGE[1] + CONE_SLOPE * (R_S - CONE_EDGE[0])


DRIVER_FRONT_Y = -114.4544448835993    # Y of the flange's front. Pinned 2026-12-25 (Q head): it was the ES curve's full height behind the old
                                       # petal tips' plane (Y -162.089); Q no longer lands there, but the driver keeps its place


def pocket_cover():
    """plastic over a screw pocket: the flat ring's height (q_profile.z_ring) less the pocket's depth (1.265 mm with the present
    estimate; never under COVER_MIN, the ring's height has that floor)"""
    import q_profile                  # here, not at the top: q_profile reads this module when it loads
    return q_profile.z_ring() - POCKET['depth']


def lip_wall():
    """least plastic between a screw pocket and the ring's inner lip: at the back face, where both are chamfered"""
    return HOLE_PCR - POCKET['d'] / 2 - R_S - 2 * BACK_CHAMFER
