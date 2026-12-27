# Box: cut list, holes and screws (one box)

Written by `box/box_drawings.py` from `box/box_layout.py`; do not edit by hand. All sizes in mm. Each panel's holes are measured from two of its own edges, as on its drawing (B02 to B06, with B03b and B04b for the inner faces of the bottom and the baffle). "through" = drilled right through; a number = depth from the face named. The left side panel is the right one mirrored front to back (its holes are symmetric, so the same numbers work). Box outer 260 x 360 x 774 (W x D x H), inside 222 x 319 x 736.

Threaded inserts (ALL-NUT B063, 304 stainless, hex drive): the holes for them, Ø4.7 (M3 x 8) and Ø6.1 (M4 x 10), are starting sizes from Accu-Components' chart for comparable inserts (4.6-4.8 and 6.0-6.2), not the seller's figure, which the listing does not give: try one in an off-cut first (docs/box-build.md, section 5) and drill what that test settles.

## Cut list

| part | qty | size | thickness | notes |
|---|---|---|---|---|
| top | 1 | 260 x 360 | 19 | width x depth |
| bottom | 1 | 260 x 360 | 19 | width x depth |
| baffle | 1 | 260 x 736 | 22 | width x height |
| back | 1 | 260 x 736 | 19 | width x height |
| side_left | 1 | 319 x 736 | 19 | depth x height |
| side_right | 1 | 319 x 736 | 19 | depth x height |
| brace | 2 | 222 x 319 | 19 | width x depth; four windows 63.5 x 112, corners R6, between rails 35 and bars 25 on the centre lines; a Ø16 hole through the back rail on the middle, 17.5 from the back edge |
| corner block | 8 | 60 x 60 | 19 | two glued in each inner corner of the floor, under the feet |
| backing block | 4 | 40 x 40 | 19 | two glued in each upper front inner corner, against the top, the baffle and the side, behind the corner cut |

## top, outer face (drawing B02)

u from the left edge (seen from the front); v from the front edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | cable hole (the two coax cords; a printed guide glued on each face) | 12 | through | 130 | 281.5 |
| 2 | M6 E-nut for a head stud (drill through CH_DrillGuide) | 8.5 | 15 | 30 | 116.5 |
| 3 | M6 E-nut for a head stud (drill through CH_DrillGuide) | 8.5 | 15 | 230 | 116.5 |
| 4 | M6 E-nut for a head stud (drill through CH_DrillGuide) | 8.5 | 15 | 30 | 206.5 |
| 5 | M6 E-nut for a head stud (drill through CH_DrillGuide) | 8.5 | 15 | 230 | 206.5 |

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 6, at (u, v) (9.5, 110.5), (9.5, 205.8), (9.5, 301), (40, 350.5), (130, 350.5), (220, 350.5).

The right side's screws through this panel (M4 x 30 countersunk socket screw (ISO 10642), through Ø4.5 countersunk for its Ø9 head, into M4 x 10 inserts in the right side's top edge: the Ø3 pilot drilled at the dry fit, opened with the box apart to Ø6.1 x 13 and the insert set flush (Ø6.1 a start, from Accu-Components' chart, 6.0-6.2: try an insert in an off-cut edge first)): 3, at (u, v) (250.5, 110.5), (250.5, 205.8), (250.5, 301).

## bottom, outer face (drawing B03)

u from the left edge (seen from the front); v from the front edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | foot: M8 E-nut 20 long, flush | 11 | 20 | 32 | 32 |
| 2 | foot: M8 E-nut 20 long, flush | 11 | 20 | 228 | 32 |
| 3 | foot: M8 E-nut 20 long, flush | 11 | 20 | 32 | 328 |
| 4 | foot: M8 E-nut 20 long, flush | 11 | 20 | 228 | 328 |
| 5 | foot: bore past the E-nut, into the corner block | 9 | 32 | 32 | 32 |
| 6 | foot: bore past the E-nut, into the corner block | 9 | 32 | 228 | 32 |
| 7 | foot: bore past the E-nut, into the corner block | 9 | 32 | 32 | 328 |
| 8 | foot: bore past the E-nut, into the corner block | 9 | 32 | 228 | 328 |
| 9 | foot: turn-stop pin, Ø6 x 16 steel dowel | 6.5 | 11 | 32 | 52 |
| 10 | foot: turn-stop pin, Ø6 x 16 steel dowel | 6.5 | 11 | 228 | 52 |
| 11 | foot: turn-stop pin, Ø6 x 16 steel dowel | 6.5 | 11 | 32 | 308 |
| 12 | foot: turn-stop pin, Ø6 x 16 steel dowel | 6.5 | 11 | 228 | 308 |

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 7, at (u, v) (9.5, 71.5), (9.5, 180), (9.5, 288.5), (74, 11), (74, 350.5), (186, 11), (186, 350.5).

The right side's screws through this panel (M4 x 30 countersunk socket screw (ISO 10642), through Ø4.5 countersunk for its Ø9 head, into M4 x 10 inserts in the right side's bottom edge: the Ø3 pilot drilled at the dry fit, opened with the box apart to Ø6.1 x 13 and the insert set flush (Ø6.1 a start, from Accu-Components' chart, 6.0-6.2: try an insert in an off-cut edge first)): 3, at (u, v) (250.5, 71.5), (250.5, 180), (250.5, 288.5).

## bottom, inner face (drawing B03b)

u from the left edge (seen from above, front at the bottom); v from the front edge.

The crossover board's six feet stand on M3 x 8 threaded inserts (ALL-NUT B063, 304 stainless, hex drive), set flush on the bench before the glue-up (docs/box-build.md, 5.5): the four over the corner blocks in the blocks' tops, the two at mid-length in the floor; M3 x 14 pan head (ISO 7045, PH1) with an M3 washer (ISO 7089, 0.5 thick, Ø7), through each foot's grommet into its insert. Ø4.7 x 10: Ø4.7 is a start, from Accu-Components' chart for comparable inserts (4.6-4.8), not the seller's figure: try one in an off-cut first.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | board foot: M3 x 8 insert in the corner block (M3 x 14 through a grommet) | 4.7 | 10 | 35 | 68 |
| 2 | board foot: M3 x 8 insert in the corner block (M3 x 14 through a grommet) | 4.7 | 10 | 225 | 68 |
| 3 | board foot: M3 x 8 insert in the floor (M3 x 14 through a grommet) | 4.7 | 10 | 35 | 183 |
| 4 | board foot: M3 x 8 insert in the floor (M3 x 14 through a grommet) | 4.7 | 10 | 225 | 183 |
| 5 | board foot: M3 x 8 insert in the corner block (M3 x 14 through a grommet) | 4.7 | 10 | 35 | 298 |
| 6 | board foot: M3 x 8 insert in the corner block (M3 x 14 through a grommet) | 4.7 | 10 | 225 | 298 |

## baffle, outer face (drawing B04)

u from the left edge (seen from the front); v from the bottom edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | woofer recess, for its frame to lie flush: rout it before the cut-out | 235 | 10 | 130 | 618 |
| 2 | woofer cut-out | 205 | through | 130 | 618 |
| 3 | socket for the woofer guard (drill through BX_WooferTemplate) | 10 | 13 | 130 | 492.5 |
| 4 | socket for the woofer guard (drill through BX_WooferTemplate) | 10 | 13 | 17.2 | 673 |
| 5 | socket for the woofer guard (drill through BX_WooferTemplate) | 10 | 13 | 242.8 | 673 |
| 6 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 88.1 | 516.8 |
| 7 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 171.9 | 516.8 |
| 8 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 28.8 | 576.1 |
| 9 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 231.2 | 576.1 |
| 10 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 28.8 | 659.9 |
| 11 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 231.2 | 659.9 |
| 12 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 88.1 | 719.2 |
| 13 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 171.9 | 719.2 |

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 6, at (u, v) (9.5, 40), (9.5, 162.6), (9.5, 285.2), (9.5, 407.8), (9.5, 530.4), (9.5, 653).

The right side's screws through this panel (M4 x 30 countersunk socket screw (ISO 10642), through Ø4.5 countersunk for its Ø9 head, into M4 x 10 inserts in the right side's front edge: the Ø3 pilot drilled at the dry fit, opened with the box apart to Ø6.1 x 13 and the insert set flush (Ø6.1 a start, from Accu-Components' chart, 6.0-6.2: try an insert in an off-cut edge first)): 6, at (u, v) (250.5, 40), (250.5, 162.6), (250.5, 285.2), (250.5, 407.8), (250.5, 530.4), (250.5, 653).

## baffle, inner face (drawing B04b)

u from the left edge (as B04: the holes are symmetric); v from the bottom edge, the inner floor.

Rw's plate stands on four 10 mm spacers on M4 x 10 threaded inserts (ALL-NUT B063, 304 stainless, hex drive): they are NOT set with the box; mark them at the refit through the plate, while the right side is off (the refit may change Rw), and set them flush; M4 x 20 pan head (ISO 7045, PH2) through the plate and a spacer into each. Ø6.1 x 12: Ø6.1 is a start, from Accu-Components' chart for comparable inserts (6.0-6.2), not the seller's figure: try one in an off-cut first.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | heat sink plate: M4 x 10 insert, set at the refit through the plate (M4 x 20 through a 10 mm spacer) | 6.1 | 12 | 70 | 55 |
| 2 | heat sink plate: M4 x 10 insert, set at the refit through the plate (M4 x 20 through a 10 mm spacer) | 6.1 | 12 | 190 | 55 |
| 3 | heat sink plate: M4 x 10 insert, set at the refit through the plate (M4 x 20 through a 10 mm spacer) | 6.1 | 12 | 70 | 170 |
| 4 | heat sink plate: M4 x 10 insert, set at the refit through the plate (M4 x 20 through a 10 mm spacer) | 6.1 | 12 | 190 | 170 |

## back, outer face (drawing B05)

u from the left edge (seen from behind); v from the bottom edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | binding post | 4.5 | through | 117.5 | 81 |
| 2 | binding post | 4.5 | through | 142.5 | 81 |

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 10, at (u, v) (59, 201), (59, 442), (201, 201), (201, 442), (250.5, 40), (250.5, 171.2), (250.5, 302.4), (250.5, 433.6), (250.5, 564.8), (250.5, 696).

The right side's screws through this panel (M4 x 30 countersunk socket screw (ISO 10642), through Ø4.5 countersunk for its Ø9 head, into M4 x 10 inserts in the right side's back edge: the Ø3 pilot drilled at the dry fit, opened with the box apart to Ø6.1 x 13 and the insert set flush (Ø6.1 a start, from Accu-Components' chart, 6.0-6.2: try an insert in an off-cut edge first)): 6, at (u, v) (9.5, 40), (9.5, 171.2), (9.5, 302.4), (9.5, 433.6), (9.5, 564.8), (9.5, 696).

## side right, outer face (drawing B06)

u from the front edge; v from the bottom edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | radiator recess, for its frame to lie flush: rout it before the cut-out | 219 | 8 | 159.5 | 321.5 |
| 2 | radiator cut-out | 190 | through | 159.5 | 321.5 |
| 3 | socket for the radiator guard (drill through BX_RadiatorTemplate) | 10 | 13 | 76.4 | 238.4 |
| 4 | socket for the radiator guard (drill through BX_RadiatorTemplate) | 10 | 13 | 242.6 | 238.4 |
| 5 | socket for the radiator guard (drill through BX_RadiatorTemplate) | 10 | 13 | 76.4 | 404.6 |
| 6 | socket for the radiator guard (drill through BX_RadiatorTemplate) | 10 | 13 | 242.6 | 404.6 |
| 7 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 119.9 | 225.9 |
| 8 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 199.1 | 225.9 |
| 9 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 255.1 | 281.9 |
| 10 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 63.9 | 281.9 |
| 11 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 63.9 | 361.1 |
| 12 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 255.1 | 361.1 |
| 13 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 119.9 | 417.1 |
| 14 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 199.1 | 417.1 |

The right side's screws through this panel (M4 x 30 countersunk socket screw (ISO 10642), through Ø4.5 countersunk for its Ø9 head, into an M4 x 10 insert in each brace's right end (on the left side these four are chipboard screws, into pilots in the braces' left ends): the Ø3 pilot drilled at the dry fit, opened with the box apart to Ø6.1 x 13 and the insert set flush (Ø6.1 a start, from Accu-Components' chart, 6.0-6.2: try an insert in an off-cut edge first)): 4, at (u, v) (40, 201), (40, 442), (279, 201), (279, 442).

## Brace, seen from above, front edge at the bottom (drawing B07)

u from the left edge, v from the front edge, both of the brace (222 x 319). Rails 35, bars 25 on the centre lines.

| # | what | size | u0 | u1 | v0 | v1 |
|---|---|---|---|---|---|---|
| 1 | window, corners R6 | 63.5 x 112 | 35 | 98.5 | 35 | 147 |
| 2 | window, corners R6 | 63.5 x 112 | 123.5 | 187 | 35 | 147 |
| 3 | window, corners R6 | 63.5 x 112 | 35 | 98.5 | 172 | 284 |
| 4 | window, corners R6 | 63.5 x 112 | 123.5 | 187 | 172 | 284 |
| 5 | wire hole, through the back rail (centre in u0, v0) | Ø16 | 111 | | 301.5 | |

## Totals

- 4.0 x 50 chipboard screw, countersunk: 33 per box.
- M4 x 30 countersunk socket screw (ISO 10642): 22 per box, the right side's, into M4 x 10 inserts.
- Threaded inserts (ALL-NUT B063, 304 stainless, hex drive): M3 x 8, 6 per box (the board's feet); M4 x 10, about 38 per box (the right side's 22, Rw's plate 4, the cable-tie mounts about 12).
- M4 T-nuts: 24 per box (woofer 8, radiators 2 x 8).
