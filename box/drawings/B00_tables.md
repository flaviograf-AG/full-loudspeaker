# Box: cut list, holes and screws (one box)

Written by `box/box_drawings.py` from `box/box_layout.py`; do not edit by hand. All sizes in mm. Each panel's holes are measured from two of its own edges, as on its drawing (B02-B06b). "through" = drilled right through; a number = depth from the face named. The left side panel is the right one mirrored front to back (its holes are symmetric, so the same numbers work); the heat sink pilots are on the right side only.

## Cut list

| part | qty | size | thickness | notes |
|---|---|---|---|---|
| top | 1 | 260 x 360 | 19 | width x depth |
| bottom | 1 | 260 x 360 | 19 | width x depth |
| baffle | 1 | 260 x 733 | 22 | width x height |
| back | 1 | 260 x 733 | 19 | width x height |
| side_left | 1 | 319 x 733 | 19 | depth x height |
| side_right | 1 | 319 x 733 | 19 | depth x height |
| brace | 2 | 222 x 319 | 19 | width x depth; window 152 x 249, corners R6 |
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

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 11, at (u, v) (9.5, 110.5), (9.5, 205.8), (9.5, 301), (40, 350.5), (109, 11), (130, 350.5), (151, 11), (220, 350.5), (250.5, 110.5), (250.5, 205.8), (250.5, 301).

## bottom, outer face (drawing B03)

u from the left edge (seen from the front); v from the front edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | foot: M8 E-nut 20 long, flush | 11 | 20 | 51 | 52 |
| 2 | foot: M8 E-nut 20 long, flush | 11 | 20 | 209 | 52 |
| 3 | foot: M8 E-nut 20 long, flush | 11 | 20 | 51 | 311 |
| 4 | foot: M8 E-nut 20 long, flush | 11 | 20 | 209 | 311 |
| 5 | foot: bore past the E-nut, into the corner block | 9 | 32 | 51 | 52 |
| 6 | foot: bore past the E-nut, into the corner block | 9 | 32 | 209 | 52 |
| 7 | foot: bore past the E-nut, into the corner block | 9 | 32 | 51 | 311 |
| 8 | foot: bore past the E-nut, into the corner block | 9 | 32 | 209 | 311 |
| 9 | foot: turn-stop pin, Ø6 x 16 steel dowel | 6.5 | 11 | 51 | 72 |
| 10 | foot: turn-stop pin, Ø6 x 16 steel dowel | 6.5 | 11 | 209 | 72 |
| 11 | foot: turn-stop pin, Ø6 x 16 steel dowel | 6.5 | 11 | 51 | 331 |
| 12 | foot: turn-stop pin, Ø6 x 16 steel dowel | 6.5 | 11 | 209 | 331 |

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 12, at (u, v) (9.5, 62), (9.5, 181.5), (9.5, 301), (40, 11), (40, 350.5), (130, 11), (130, 350.5), (220, 11), (220, 350.5), (250.5, 62), (250.5, 181.5), (250.5, 301).

## baffle, outer face (drawing B04)

u from the left edge (seen from the front); v from the bottom edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | woofer cut-out | 205 | through | 130 | 615 |
| 2 | socket for the woofer guard (drill through BX_WooferTemplate) | 10 | 13 | 130 | 490.5 |
| 3 | socket for the woofer guard (drill through BX_WooferTemplate) | 10 | 13 | 18.1 | 669.6 |
| 4 | socket for the woofer guard (drill through BX_WooferTemplate) | 10 | 13 | 241.9 | 669.6 |
| 5 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 88.1 | 513.8 |
| 6 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 171.9 | 513.8 |
| 7 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 28.8 | 573.1 |
| 8 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 231.2 | 573.1 |
| 9 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 28.8 | 656.9 |
| 10 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 231.2 | 656.9 |
| 11 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 88.1 | 716.2 |
| 12 | woofer screw: M4 T-nut pressed in from behind | 5.6 | through | 171.9 | 716.2 |

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 12, at (u, v) (9.5, 40), (9.5, 160.3), (9.5, 280.6), (9.5, 400.9), (9.5, 521.2), (9.5, 641.5), (250.5, 40), (250.5, 160.3), (250.5, 280.6), (250.5, 400.9), (250.5, 521.2), (250.5, 641.5).

## back, outer face (drawing B05)

u from the left edge (seen from behind); v from the bottom edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | binding post | 4.5 | through | 117.5 | 81 |
| 2 | binding post | 4.5 | through | 142.5 | 81 |

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 16, at (u, v) (9.5, 40), (9.5, 170.6), (9.5, 301.2), (9.5, 431.8), (9.5, 562.4), (9.5, 693), (59, 198), (59, 439), (201, 198), (201, 439), (250.5, 40), (250.5, 170.6), (250.5, 301.2), (250.5, 431.8), (250.5, 562.4), (250.5, 693).

## back, inner face (drawing B05b)

u from the left edge (seen from the front); v from the bottom edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | board W foot: 3.0 x 20 screw through a grommet | 2 | 14 | 35 | 466.5 |
| 2 | board W foot: 3.0 x 20 screw through a grommet | 2 | 14 | 225 | 466.5 |
| 3 | board W foot: 3.0 x 20 screw through a grommet | 2 | 14 | 35 | 552.5 |
| 4 | board W foot: 3.0 x 20 screw through a grommet | 2 | 14 | 225 | 552.5 |
| 5 | board C foot: 3.0 x 20 screw through a grommet | 2 | 14 | 35 | 584 |
| 6 | board C foot: 3.0 x 20 screw through a grommet | 2 | 14 | 225 | 584 |
| 7 | board C foot: 3.0 x 20 screw through a grommet | 2 | 14 | 35 | 708 |
| 8 | board C foot: 3.0 x 20 screw through a grommet | 2 | 14 | 225 | 708 |

## side right, outer face (drawing B06)

u from the front edge; v from the bottom edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | radiator cut-out | 190 | through | 159.5 | 318.5 |
| 2 | socket for the radiator guard (drill through BX_RadiatorTemplate) | 10 | 13 | 77.1 | 236.1 |
| 3 | socket for the radiator guard (drill through BX_RadiatorTemplate) | 10 | 13 | 241.9 | 236.1 |
| 4 | socket for the radiator guard (drill through BX_RadiatorTemplate) | 10 | 13 | 77.1 | 400.9 |
| 5 | socket for the radiator guard (drill through BX_RadiatorTemplate) | 10 | 13 | 241.9 | 400.9 |
| 6 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 119.9 | 222.9 |
| 7 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 199.1 | 222.9 |
| 8 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 255.1 | 278.9 |
| 9 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 63.9 | 278.9 |
| 10 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 63.9 | 358.1 |
| 11 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 255.1 | 358.1 |
| 12 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 119.9 | 414.1 |
| 13 | radiator screw: M4 T-nut pressed in from inside | 5.6 | through | 199.1 | 414.1 |

Screws through this panel (4.0 x 50 chipboard screw, countersunk, pilot Ø3 in the edge, Ø4.5 through this panel, countersunk): 4, at (u, v) (40, 198), (40, 439), (279, 198), (279, 439).

## side right, inner face (drawing B06b)

u from the front edge (as B06); v from the bottom edge.

| # | what | Ø | depth | u | v |
|---|---|---|---|---|---|
| 1 | heat sink plate: 4 x 25 screw through a 10 mm spacer | 3 | 12 | 58 | 517 |
| 2 | heat sink plate: 4 x 25 screw through a 10 mm spacer | 3 | 12 | 178 | 517 |
| 3 | heat sink plate: 4 x 25 screw through a 10 mm spacer | 3 | 12 | 58 | 647 |
| 4 | heat sink plate: 4 x 25 screw through a 10 mm spacer | 3 | 12 | 178 | 647 |

## Totals

- 4.0 x 50 chipboard screw, countersunk: 59 per box.
- M4 T-nuts: 24 per box (woofer 8, radiators 2 x 8).
