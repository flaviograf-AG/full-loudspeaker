# Building the box (one pair)

The box is a 19 mm MDF column, 260 wide, 360 deep and 771 tall, with a 22 mm front panel and two window braces inside.
The woofer goes in the front, near the top, and the two upper front corners are cut off at 45 degrees. A passive
radiator goes on each side, between the braces. The crossover sits
on two printed boards on the inside of the back, and the printed head sits on top. The box stands on four printed feet
on gel pads and leans back 2° (the owner's choice), because the front feet are 9.0 mm taller. The tweeter's
centre, 95 mm above the box top, sits 906 mm above the floor, and its axis rises to about 1.01 m at 3 m, seated ear
height. This guide gives every cut, hole, screw and glue step for one box; build the pair side by side.

**The box's height, 771 mm, is final.** The feet hold the box 30 mm above the floor at the back, which puts the tweeter at
906 (section 12).

Every number here comes from `box/box_layout.py` (the single source of the box's sizes) and `box/board_layout.py`
(the crossover boards). The program writes the full hole and screw tables into
[`box/drawings/B00_tables.md`](../box/drawings/B00_tables.md), and the dimensioned sheets into
[`box/drawings/box_drawings.pdf`](../box/drawings/box_drawings.pdf) (B01-B09). If this text and the drawings ever
differ, go by the drawings: they are regenerated from the program, and this text is not. The crossover boards' wiring
is drawn on sheets B10 to B12 (`box/board_wiring.py`, section 10.1). The 3D model of the whole
speaker is [`box/assembly.glb`](../box/assembly.glb); it opens in Windows 3D Viewer or any glTF viewer.

All sizes are in millimetres. "From the left edge" means seen from the front unless the step says otherwise.

## 1. What you are building

| | |
|---|---|
| Outer size | 260 wide x 360 deep x 771 tall; leaning back 2° |
| Panels | 19 mm MDF; the front panel (baffle) 22 mm MDF |
| How the panels meet | top and bottom cover everything; the baffle and back cover the sides' front and back edges; the sides stand between them |
| Inside | 222 x 319 x 733 |
| Air | 51.91 L inside, 50.15 L net (the air budget below; target 50 L) |
| Braces | two window frames, 19 mm, glued to all four walls: the upper one's top face 303.5 below the top, the lower one's 544.5 below the top |
| Woofer | SB Acoustics SB23CACS45-4, centre 137 below the top (232 under the coax's axis), on 8 M4 T-nuts |
| Corner cuts | the two upper front corners sawn off at 45°, 80 along each of the three edges, each backed inside by a backing block: two glued 19 mm MDF squares 40 x 40 (section 7) |
| Passive radiators | 2 x SB Acoustics SB20PFCR-00 with 35 g added on each, one per side, centres 433.5 below the top and 181.5 behind the front face, on 8 M4 T-nuts each |
| Crossover | board W (woofer) and board C (coax) on the back's inner face above the upper brace; the 50 W resistor Rz on an aluminium plate on the right side |
| Feet | 4 printed feet, each on two gel pads and held by one M8 bolt into a zinc M8 E-nut 20 long, centres 51 from the side faces, over two glued 19 mm MDF squares in each inner corner of the floor; a steel pin in each stops it turning; the front pair 9.0 mm taller for a 2° backward tilt (section 12) |
| Binding posts | 2 through Ø4.5 holes in the back, 100 above the bottom face, red (+) on the right seen from behind |

![The whole speaker](../box/renders/assembly_front_three_quarter.png)

### Air budget

The bass was designed for 50 L of net air. That is the space inside the walls, less everything that stands in it,
plus the air in the drivers' cut-outs. `box/box_layout.py` keeps this budget (its `displacement_ledger()`), and
`box/build_box.py` measures the braces, boards, corner blocks and backing blocks (with the cuts) again as solids in the
3D model and fails if the two disagree.

| item | litres | how |
|---|---|---|
| inside the walls | 51.910 | 222 x 319 x 733 |
| two window braces | -1.254 | each 222 x 319 x 19 less its window 152 x 249 with R6 corners: (70 818 - 37 817) mm² x 19 = 0.627 L |
| corner blocks under the feet | -0.547 | 4 stacks of 2 x 60 x 60 x 19 |
| backing blocks and corner cuts | -0.122 | 2 stacks of 2 x 40 x 40 x 19; the cuts take the inside's corner only where the blocks fill it |
| crossover parts | -0.490 | each stocked part's own size (`analysis/parts_bom.json`; the 50 W resistor in the next row but one) |
| crossover boards | -0.248 | the two printed boards with their ribs and feet |
| hot resistor on its plate | -0.093 | plate 140 x 150 x 3, plus the resistor |
| inner cable guide | -0.015 | its outline |
| wires, posts' studs, screws | -0.040 | estimate |
| woofer | +0.179 | its Ø205 x 22 cut-out holds 0.726 L of air, and its motor, basket arms, cone and rim behind the baffle's front take 0.547 L (SB's 3D model) |
| two radiators | +0.838 | each Ø190 x 19 cut-out holds 0.539 L, and the radiator's parts inside take 0.12 L |
| felt lining, sealant | 0 | not counted: the felt's fibre takes 0.1-1 L (2-20 % of its volume, by type) but makes the air behave slightly larger, and the sealant fillets take about 0.1-0.2 L; together at most about 0.2 Hz of tuning |
| **net** | **50.118** | |

A box 1 L smaller tunes about 0.2 Hz higher, so the estimates in this budget hardly matter. The added mass on the
radiators sets the tuning (section 13).

## 2. Materials (one box; double everything for the pair)

### Wood and glue

| item | quantity | note |
|---|---|---|
| MDF 19 mm | half of one 2440 x 1220 sheet | the pair's walls, braces, 16 corner blocks and 8 backing blocks all come from one sheet (drawing B08) |
| MDF 22 mm | one piece 260 x 733 | the baffle; one 1220 x 610 piece makes both baffles |
| wood glue, PVA, D3 | about 250 ml | all glued joints, the corner and backing blocks |
| sealant, acrylic or polyurethane | one cartridge | a bead along every inside joint, the posts, the T-nuts, the cable guide |
| epoxy, 5-minute | small pack | under the T-nuts' flanges, on the E-nuts' threads, the feet's pins |
| wood filler, primer, paint | as needed | screw heads and edges |
| edge sealer: PVA glue thinned 1:1 with water, or a sanding sealer | as needed | the cut edges and the corner cuts' faces, before the primer (section 7, step 11) |

### Screws and fittings

| item | quantity | where |
|---|---|---|
| chipboard screw 4.0 x 50, countersunk | 59 | panel joints (47) and braces (12); positions in B00 and on each sheet |
| T-nut M4, four prongs, barrel 8 long, flange Ø16 | 24 | woofer 8, radiators 2 x 8, pressed into Ø5.6 holes from inside (McMaster gives 5.6 for M4; check yours in the off-cut) |
| socket-head screw M4 x 30 (DIN 912) | 8 | woofer: through its flange (8.5) and the foam tape into the baffle (22), the screw takes 4.5 mm of the T-nut's 8 mm barrel with the tape uncompressed and about 6 with it squeezed, at least the screw's own diameter either way |
| socket-head screw M4 x 25 (DIN 912) | 16 | radiators: flange 6.5 + tape + side 19, the same 4.5-6 mm in the barrel |
| closed-cell foam tape 3 x 10 | about 2.2 m | gasket under the woofer's and radiators' flanges |
| printed feet, 2 front and 2 back (`box/print/BX_FootFront.stl`, `BX_FootBack.stl`, below) | 4 | the feet (owner's choice, 2026-12-25) |
| bean gel pads, 95 x 24 x 2 (the owner's; source in the design, `docs/superpowers/specs/2026-12-25-printed-feet-design.md`, section 9) | 8 | two under each foot; measure one bean of the batch first (section 12) |
| socket-head screw M8 x 40 (ISO 4762) | 2 | the back feet |
| socket-head screw M8 x 50 (ISO 4762) | 2 | the front feet |
| washer M8, large (DIN 9021, Ø24 x 2) | 4 | under each bolt head, to spread the load on the plastic |
| dowel pin Ø6 x 16, hardened steel (ISO 8734) | 4 | one in each foot, against turning |
| threadlocker, medium strength | 1 small bottle | on the feet's bolts |
| zinc alloy E-nut M8, 20 long | 4 | in the bottom, from outside |
| M6 threaded insert for wood (E-nut), 13-15 long | 4 | in the top, for the head's studs (head/README), in Ø8.5 x 15 holes |
| binding posts, Ø4.5 stud | 1 pair | the owner's posts |
| grommet M3 x 6.6 (OD 6, groove 1.6 at Ø3.8) | 8 | the boards' feet |
| pan-head screw 3.0 x 20 + M3 washer | 8 each | through the grommets into the back |
| aluminium plate 140 x 150 x 3 | 1 | carries Rz: four Ø4.5 holes 10 in from its edges (120 x 130 apart, as the pilots), and two M3 holes marked through Rz's own mounting holes, centred |
| spacer 10 long, bore at least 4.2 | 4 | under the plate |
| pan-head screw 4.0 x 25 | 4 | plate to the right side (10 spacer + 3 plate + 12 into the MDF, 7 left) |
| screw M3 x 10 + nut, thermal paste | 2 | Rz onto the plate |
| added mass for each radiator, M6 | 35 g each | the radiator's rear M6 thread: a bolt and washers weighed to 35 g |
| wire 1.5 mm² (about 15 AWG), red and black | 3.5 m each | posts to boards (one wire from each post to each board: 0.8 m to W, 1.0 m to C), board W to the woofer (0.5 m each), Rz (0.8 m each), with some spare |
| cable ties 2.5 wide | 30 | through the boards' slots: two for each coil and capacitor (22), with spare |
| felt 10 mm | about 0.6 m² | wall lining (section 9) |

### Printed parts (PETG)

| file | quantity | what |
|---|---|---|
| `box/print/XB_GrommetTest.stl` | 1 | print first: tabs with 3.6 / 3.8 / 4.0 holes; snap a grommet into each and keep the size that holds without tearing (the boards use 3.8) |
| `box/print/XB_BoardW.stl` | 1 | board W, 210 x 106, face down, no supports, 134 g |
| `box/print/XB_BoardC.stl` | 1 | board C, 210 x 144, face down, no supports, 176 g |
| `box/print/BX_FootFront.stl`, `BX_FootBack.stl` | 2 each | the feet (section 12): back 29.00 mm, front 38.04 mm tall |
| `head/print/CH_CableGuide.stl` | 2 | one glued on each face of the top, around the cable hole |
| `head/print/CH_DrillGuide.stl` | 1 | guides the drill for the head's studs |
| `box/print/BX_WooferGuard.stl` (1), `BX_RadiatorGuard.stl` (2), `BX_Socket.stl` (11), `BX_WooferTemplate.stl`, `BX_RadiatorTemplate.stl` | as listed | the driver guards, their sockets and drilling templates (design: docs/superpowers/specs/2026-12-19-driver-guards-design.md) |

### Crossover parts (one box)

**Don't buy these yet.** They are fitted to the manufacturers' published curves. Measure the finished box and head
first (section 13 and `docs/measuring.md`), refit the crossover to those measurements, and buy what the refit names:
some values will move.

From `analysis/parts_bom.json`: one stocked part per position (14 parts), all from quint-store's crossover range
except the 50 W resistor, which quint-store doesn't stock (its largest is 20 W). The values were rounded to stocked
parts and the response checked again with them (chart `analysis/charts/19_stocked_parts.png`). Prices are
quint-store's on 2026-12-24, VAT included; the resistor's is RS Ireland's, as a guide.

| part | value | item | board | price |
|---|---|---|---|---|
| L1 | 6.8 mH | Jantzen H-core coil 1.4 mm, 000-5173 (0.28 Ω) | W | € 35.76 |
| C1 | 150 µF | Jantzen ECap 100 V, 001-0080 | W | € 5.32 |
| Lz | 15 mH | Jantzen H-core coil 1.4 mm, 000-5241 (0.55 Ω) | W | € 53.86 |
| Cz | 560 µF | Jantzen ECap 100 V, 001-0095 | W | € 15.88 |
| Rz | 3.3 Ω 50 W | Arcol HS50 (RS) | aluminium plate | € 4.61 |
| Rm | 3.3 Ω | Jantzen ceramic 20 W | C | € 1.99 |
| C2 | 56 µF | Jantzen ECap 100 V, 001-0065 | C | € 3.22 |
| L2 | 6.8 mH | Jantzen air-core 0.7 mm, 000-1333 (2.85 Ω) | C | € 19.36 |
| L3 | 1.0 mH | Jantzen air-core 0.7 mm, 000-1409 (0.85 Ω) | C | € 9.10 |
| C3 | 3.9 µF | Jantzen Cross Cap 400 V, 001-0246 | C | € 2.63 |
| Rt | 4.3 Ω | Jantzen ceramic 20 W | C | € 1.99 |
| C4 | 2.7 µF | Jantzen Cross Cap 400 V, 001-0240 | C | € 2.03 |
| L4 | 0.12 mH | Jantzen air-core 1.0 mm, 000-1682 (0.14 Ω) | C | € 4.84 |
| C5 | 18 µF | Jantzen Cross Cap 400 V, 001-0270 | C | € 11.32 |
| | | | **one speaker** | **€ 171.91** |

The pair costs € 343.82 in parts, before shipping, wire and the resistor's plate. (These are the values of the crossover
refit of 2026-12-25, with the Q head's simulated effect in the model and the woofer 232 mm under the coax: L1, C2, L2
and C3 changed; before it, 5.6 mH, 82 µF, 4.7 mH and 5.1 µF, € 359.76 the pair.)

The speaker's impedance falls to 3.1 Ω near 27 Hz (3.0 Ω with the fitted values). Use an amplifier rated into 2 Ω.

**Two limits of the 20 W resistors.** Music puts well under 1 W into each (10 W of pink noise: 0.45 W in Rm,
0.59 W in Rt). A long sine at full power is another matter: 100 W into the speaker puts 15.3 W into Rm near 560 Hz,
inside its rating, and 28.4 W into Rt near 10 kHz, over it. So don't run long loud sine sweeps or test tones; the
tweeter behind Rt would take as much heat, and SICA gives it no power rating of its own.

## 3. Tools

- A table saw or track saw: square, repeatable cuts are what make the box airtight.
- A router with a circle jig and a 6-8 mm spiral bit for the round cut-outs, and a straight bit with a guide bush or
  bearing for the brace windows.
- A drill with a depth stop, bits Ø2, 3, 4.5, 5.6, 6, 6.5, 8.5, 9, 10, 11 and 12, and a countersink.
- A drill-driver with an adjustable clutch, for the 59 panel screws.
- A fine pull saw (a Japanese ryoba or dozuki) and a straight, flat board about 300 long with 120-grit paper glued on,
  for the corner cuts (section 7).
- A digital angle gauge (or a phone's level) for the tilt.
- A torque screwdriver that reaches 1.5 Nm, with a 6 mm hex bit, for the feet's bolts.
- Clamps: at least six that open to 800 mm. A large square.
- A soldering iron of 60 W or more (for the coils' 1.4 mm wire), solder, heat-shrink, a multimeter.
- For the tuning check (section 13): a measurement interface with REW, a DATS, or a similar impedance meter.
- A dust mask, FFP2 at least and better FFP3, and a vacuum or dust extractor on the saw, the router and the sander. MDF
  dust is very fine; the hand-sanded corner cuts make the most of it.
- A helper for the first glue-up (section 7, step 1).

## 4. Cutting

Wear the dust mask and run the extraction for all the cutting, routing and sanding from here on.

**Measure your sheets first.** Every size below assumes 19.0 mm and 22.0 mm. MDF often runs a few tenths over, and
0.3 mm on each of two walls makes a brace 0.6 mm too wide. If yours differ, set `MDF_T` in `head/layout.py` (and `TB`
in `box/box_layout.py`) to what you measured and run `box/box_layout.py` and `box/box_drawings.py` again: every size,
hole and drawing follows. Either way, cut the braces last, to the dry-fitted shell (section 6).

Cut list for one box (the pair needs twice this):

| part | qty | size | thickness |
|---|---|---|---|
| top | 1 | 260 x 360 | 19 |
| bottom | 1 | 260 x 360 | 19 |
| baffle | 1 | 260 x 733 | 22 |
| back | 1 | 260 x 733 | 19 |
| side (left, right) | 2 | 319 x 733 | 19 |
| brace | 2 | 222 x 319 | 19 |
| corner block | 8 | 60 x 60 | 19 |
| backing block | 4 | 40 x 40 | 19 |

Drawing B08 lays the pair's 19 mm parts on one 2440 x 1220 sheet:

1. Rip strip 1 at 733 wide, along the sheet's 2440 length. Cross-cut it into four sides of 319 and two backs of 260.
2. Rip strip 2 at 360 wide. Cross-cut it into four caps (tops and bottoms) of 260 and four braces of 222. Then rip the
   braces to 319, on the same fence setting as the sides' width.
3. The off-cut is about 120 mm wide. Rip one 60 mm strip from it and cross-cut the 16 corner blocks (60 x 60, about
   1010 mm of the strip). Rip one 40 mm strip and cross-cut the 8 backing blocks (40 x 40, about 350 mm of it). Keep
   the rest for test pieces: try the router jig, a T-nut, a guard socket and an E-nut in it before touching the real
   panels, and practise the corner cut on a corner glued up from three scraps.

Cut all parts that share a size on one stop, so that they match each other exactly. If the sides differ by half a
millimetre, the box will not close airtight.

Mark each part on its inner face with its name and an arrow pointing to the front. Each panel has an inner and an
outer face, and the holes are listed per face.

## 5. Machining each panel

All positions are the hole's centre, measured from two edges of that panel, as in
[`B00_tables.md`](../box/drawings/B00_tables.md). On the baffle, back and sides every "v" is measured from the panel's
own bottom edge; these panels stand on the bottom panel, so their bottom edge is 19 above the box's bottom face. On the
top and bottom, "v" is measured from the front edge.

### 5.1 Baffle (22 mm), drawing B04

1. **Woofer cut-out Ø205**, centre 130 from the left edge and 615 from the bottom edge. Rout it in three or four passes
   with the circle jig, the panel screwed to a sacrificial board.
2. **Eight Ø5.6 holes for the woofer's T-nuts**, through, on a Ø219 circle round the same centre. The first is 22.5°
   clockwise from straight up, the rest every 45°, so no hole sits on the level line and none on a guard socket.
   Positions (u from the left edge, v from the bottom edge): (171.9, 716.2), (231.2, 656.9), (231.2, 573.1),
   (171.9, 513.8), (88.1, 513.8), (28.8, 573.1), (28.8, 656.9), (88.1, 716.2). Check them against the woofer itself:
   lay it on the cut-out with its terminals pointing down.
3. **Press the T-nuts in from the inner face.** Turn each so that no prong points at the cut-out: the flanges reach
   to 1 mm inside its edge, and the prongs land on a 4 mm web. Put a drop of epoxy under each flange, then pull it home
   with an M4 screw and a large washer from the front. Leave the guard sockets for later (section 11).
4. **Twelve screw holes** for the joints into the sides: Ø4.5 through, countersunk on the front, 9.5 from each side edge,
   at 40, 160.3, 280.6, 400.9, 521.2 and 641.5 from the bottom edge. The top pair stops 40 short of where the corner
   cut will cross the screw line (681.5), so the saw meets no screw; the same holds on the top (5.4).

### 5.2 Sides (two, both the same), drawing B06

The holes are symmetric front to back, so the left side is the same panel mirrored. Only the right side (seen from
the front) carries the heat-sink pilots. Positions are (u from the side's own front edge, v from its bottom edge).

1. **Radiator cut-out Ø190**, centre 159.5 from the side's own front edge and 318.5 from its bottom edge.
2. **Eight Ø5.6 holes for the radiator's T-nuts**, through, on a Ø207 circle, turned 22.5° as on the baffle:
   (199.1, 414.1), (255.1, 358.1), (255.1, 278.9), (199.1, 222.9), (119.9, 222.9), (63.9, 278.9), (63.9, 358.1),
   (119.9, 414.1). Press the T-nuts in from the inner face as on the baffle: prongs turned away from the cut-out, a
   drop of epoxy under each flange. The holes go right through, so the epoxy is what keeps them airtight.
3. **Four screw holes for the braces**: Ø4.5 through, countersunk on the outer face, at (40, 198), (279, 198),
   (40, 439) and (279, 439). These land on the braces' mid-thickness.
4. **The right side only, on the inner face: four Ø3 pilots, 12 deep**, for the aluminium plate: (58, 517), (178, 517),
   (58, 647), (178, 647). The plate's centre is then 118 from this panel's front edge, which is 140 from the box's
   front face, and 170 below the top face.

The sides take no other screws: the baffle, back, top and bottom screw into their edges.

### 5.3 Back, drawings B05 (outer) and B05b (inner)

1. **Binding posts: two Ø4.5 holes**, through, 81 from the bottom edge (100 above the box's bottom face), 117.5 and
   142.5 from the left edge seen from behind (25 apart, centred). The red (+) post goes in the right-hand hole seen from
   behind.
2. **Sixteen screw holes**, Ø4.5, countersunk on the outer face. Twelve go into the sides, 9.5 from each side edge,
   at 40, 170.6, 301.2, 431.8, 562.4 and 693 from the bottom edge (not the baffle's heights: the corner cuts do not reach
   the back, so its rows run the full height). Four go into the braces, at (59, 198), (201, 198), (59, 439) and (201, 439) seen from
   behind.
3. **Inner face: eight Ø2 pilots, 14 deep**, for the boards' feet. They sit at 35 and 225 from the left edge (seen
   from the front), and at 466.5 and 552.5 (board W) and 584 and 708 (board C) from the bottom edge. Better: hold each
   printed board on its outline and mark through its own foot holes. Board W's bottom edge is 456.5 above the back's
   bottom edge and board C's is 574; both boards are 25 in from the panel's side edges.

### 5.4 Top, drawing B02

1. **Cable hole Ø12**, through, 130 from the left edge and 281.5 from the front edge.
2. **Eleven screw holes**, Ø4.5, countersunk on the outer face:
   - into the baffle: 11 from the front edge, at 109 and 151 from the left edge (two only: the corner cuts take the
     front corners);
   - into the back: 9.5 from the back edge, at 40, 130 and 220 from the left edge;
   - into the sides: 9.5 from each side edge, at 110.5, 205.8 and 301 from the front edge.

   Each screw stays 40 from where the corner cut crosses its line.
3. The head's four M6 E-nuts are drilled later, through `CH_DrillGuide`, on the finished box (section 11).

### 5.5 Bottom and corner blocks, drawing B03

1. **Twelve screw holes**, countersunk on the outer (under) face: into the baffle 11 from the front edge and into the
   back 9.5 from the back edge, each at 40, 130 and 220 from the left edge; into the sides 9.5 from each side edge, at
   62, 181.5 and 301 from the front edge.
2. **Corner blocks.** Glue two 60 x 60 squares on top of each other, then glue each stack on the bottom's inner face
   in the corner that the walls will make, 1 mm in from the walls' lines so that no block can stop a wall seating:
   20 to 80 from a side edge, 23 to 83 from the front edge at the front, and 20 to 80 from the back edge at the back.
   The blocks go inside the box; only the feet are outside. Clamp for an hour.
3. **Feet, drilled from outside once the glue has set**, at 51 and 209 from the left edge and at 52 and 311 from the
   front edge, each over its block (the feet stand wide, close to the sides):
   - Ø9, 32 deep: through the bottom and 13 into the block, so that the bolt's tip goes in past the E-nut (the drill's
     point takes the last 2.7 mm). The bore ends 25 under the block's top.
   - Ø11, 20 deep: the E-nut's bore. The E-nut is 20 long against the bottom's 19, so its last millimetre sits in the
     block. Accu-Components and McMaster both give Ø11 for an M8 x 20 zinc insert; try one in the off-cut first.
   - Ø6.5, 11 deep: the turn-stop pin's hole, 20 behind each E-nut (towards the back of the box), at 51 and 209 from the
     left edge and at 72 and 331 from the front edge. The depth is to the drill's tip, so that the pin's 8 mm go in at
     full width, clear of the drill's point. The hole stays in the bottom panel, over its block, with 8 mm of the panel's
     19 left above it.
   - Chamfer the edges of the Ø11 and Ø6.5 holes lightly with the countersink: raised MDF fibres round a hole would hold
     the foot off the box.
   - Screw the E-nut in flush with a hex key, a little epoxy on its thread.

### 5.6 Braces (two), drawing B07

1. **Window 152 x 249** in the middle of each 222 x 319 brace, leaving rails 35 wide all round, inner corners R6. Rout it
   along clamped straight-edges with a 12 mm straight bit, in three passes. A jigsaw cut cleaned up with the router also
   works.
2. **Wire hole Ø10** through the back rail, on the middle: 111 from either side edge and 17.5 from the back edge. The
   binding posts' wires pass up through both braces here.

### 5.7 Backing blocks (two stacks), drawings B02, B04 and B06

Glue two 40 x 40 squares face to face, edges flush, and clamp; make two stacks, each 40 x 40 x 38. They fill the
top compartment's two front corners, behind the corner cuts: without them the cut would open the box, because its
plane passes 11.5 inside the box's inner corner. They go in during the glue-up (section 7, step 8).

## 6. Dry fit

Clamp the bottom, the back, both sides, both braces and the baffle together without glue, with the top clamped on.
Stand each brace on the same spacers as in the glue-up (section 7, steps 3 and 5): 188.5 tall on the floor for the
lower one, 222 tall on the lower brace for the upper one. Check that:

- the diagonals of the front and of each side are equal (within 1 mm);
- the braces slide in without forcing and touch all four walls;
- the woofer sits in its cut-out with its holes on the T-nuts, and each radiator in its side;
- each backing block stands in its top front corner against the baffle and the side, its top face level with their
  top edges, and clears the woofer's cut-out (by 4.5).

Then, with the box still clamped and square, drill every screw pilot now, not during the glue-up: Ø3 and 35 deep,
through each countersunk hole into the edge behind it, the drill square to the panel. That is all 59: the back into the
sides 12, the bottom 12, the baffle into the sides 12, the top 11 and the braces 12. Lay the clamped box on its side to
reach the bottom's holes. Draw a pencil line across every joint on the outside, so that each panel goes back where it
was, and take the box apart. The glue-up then only has to glue, place and screw, and the screws in their pilots pull
each panel back to where it was drilled.

## 7. Glue-up (in this order)

Wipe off squeezed-out glue inside with a damp cloth before it sets: dried glue beads take up air and can buzz. Keep
felt and sealant off the glue lands, the strips where a brace, the baffle or the top will be glued.

Mind the glue's open time: PVA stays workable for about 5 to 10 minutes after it goes on (your glue's label gives its
own). With the pilots drilled (section 6), each step is glue, place, screw and check within that time. Rehearse each step dry
first, with the screws in their pilots. Set the drill-driver's clutch low and stop as the head goes just under the
surface: a head driven hard crushes the MDF and the surface swells round it.

Work with the box standing on its bottom: the baffle stands on the bottom's front strip and the top lies on the walls,
so gravity holds both. Lay it on its side only to drive the screws through the bottom, and never on its back, where the
binding posts stick out.

The box is closed one compartment at a time, from the bottom up, while its front is still open. Finish everything in
a compartment before the brace above it goes in. Afterwards the only ways in are the woofer's cut-out (top
compartment) and the radiators' cut-outs (middle compartment, and through the lower brace's window the bottom one).

1. **Back and sides on the bottom.** This step needs two people: four glued edges, three heavy panels and 21 screws at
   once, so rehearse it dry. Glue the bottom edges of the back and both sides, and the sides' back edges. Stand them on
   the bottom: the back flush with the bottom's back edge, the sides flush with its side edges. Screw through the back
   into the sides (12 screws). Lay the assembly on its side and screw through the bottom into the sides and the back (9
   of its 12; the three at the front go into the baffle later). Stand it up and check square. Then screw the top on dry,
   with no glue and four of its screws, into the sides and the back: it holds the walls' top edges square until the
   baffle is on (step 7).
2. **Bottom compartment, through the open front.**
   - Fit the binding posts. Each post takes two wires, one to each board: 0.8 m to board W and 1.0 m to board C, red
     on the red post and black on the black one, four wires in all. Seal round the posts on the inside, and coil the
     wires up and out through the open front.
   - Run a bead of sealant along the floor's joints with the back and the sides, up the back's two corners to the
     lower brace's position, and round each corner block.
   - Glue felt (section 9) on the floor between the blocks, and on the back and the sides below the lower brace's
     position. Stop it
     25 mm short of the front edges, where the baffle is glued, and 5 mm under the brace's position.
3. **Lower brace.** Thread the four post wires up through its wire hole. Glue its side and back edges and rest it on
   two spacers 188.5 tall standing on the floor between the corner blocks: its underside is then 207.5 above the box's
   bottom face and its top face 226.5. Check that the front's diagonals are equal, then screw through each side (2) and
   the back (2). Take the spacers out through the
   front, then run sealant along the brace's joints with the sides and the back, above and below.
4. **Middle compartment.** Seal the back's two corners between the braces, and glue felt on the back between the
   braces. The sides stay bare here: they carry the radiators.
5. **Upper brace.** The same, the wires through its hole first, on spacers 222 tall standing on the lower brace (top
   face 467.5 above the bottom face). Spacers out, sealant above and below.
6. **Top compartment.**
   - Seal the back's two corners above the upper brace.
   - Mount the aluminium plate on four 10 mm spacers with 4.0 x 25 screws into the pilots. Fix Rz onto its inner face
     with two M3 screws, thermal paste under it and its terminals towards the back. Solder 0.8 m of wire to each
     terminal.
   - Glue felt on the sides above the upper brace, 30 mm clear of the plate's edges and clear of the backing blocks'
     places (the top 38 of the side's front 40). The back above the upper brace stays bare for the boards.
7. **Baffle.** Glue the sides' front edges, both braces' front edges and the bottom's front strip. Set the baffle on the
   bottom, flush with the sides. Screw through the baffle into the sides (12), and through the bottom into the baffle
   (3; lay the box on its side for these, once the baffle's own screws are in). Unscrew the dry top. Then seal the
   baffle's inside joints: in the top compartment from the open top, in the middle one through a
   radiator cut-out, and in the bottom one through a radiator cut-out and the lower brace's window. For that one, push
   a 300 mm length of 8 mm tube over the sealant cartridge's nozzle.
8. **Backing blocks.** Glue a stack into each top front corner, against the baffle and the side: 40 along each from
   the corner, its top face flush with their top edges (check with a straight-edge laid across them). Glue its top
   face too in the next step. Run sealant along its edges against the baffle and the side.
9. **Top.** Glue one `CH_CableGuide` to the top's inner face first, its bore over the cable hole and its W and T marks
   as head/README shows. Put sealant on its lip: it also seals the hole. Glue felt on the top's inner face round it,
   clear of the glue lands and the backing blocks. Glue the top edges of the sides, back and baffle and the blocks'
   top faces, lay the top on, flush all round, and screw through it into all four walls (11 screws). Check that the cable guide's bore still lines up with the hole.
   Seal the top's inside joints through the woofer's cut-out.
10. **Corner cuts**, once the glue has set (a day). Each takes the upper front corner off at 45 degrees in every view,
    80 along each of the corner's three edges. The plane meets the top, the baffle, the side and the backing block, so
    no table saw can make it in one pass.
    1. **Mark the triangle.** From the corner, mark 80 along the top's front edge, 80 along the top's side edge, and
       80 down the front edge between the baffle and the side. Join the three marks with straight lines, one on each
       face: on the top, on the baffle and on the side.
    2. **Saw just outside the lines** with the pull saw, about 1 mm on the waste side, keeping the blade in the plane of
       all three lines. Start at the corner's tip and watch two lines at once.
    3. **Sand flat to the lines** on the straight board, moving it across the whole face so that it stays one plane;
       check with a straight-edge in several directions. Wear the mask: this makes the most dust of the whole build.

    The cut face leaves at least 10.4 mm of MDF behind it everywhere (at the backing block's lower inner corner),
    so the box stays airtight; the cut passes 15.2 clear of the woofer's frame.
11. **Finish.**
   - If you round the edges, leave the top's front and side edges sharp where the drilling guide's lips bear on them,
     so that the guide stays seated.
   - Fill the screw heads and any gaps, then sand.
   - Seal the cut edges before the primer: every panel edge, the routed cut-outs and above all the three faces of each
     corner cut, which soak up paint and raise their fibres. Brush on PVA thinned 1:1 with water (or a sanding sealer),
     let it dry, sand lightly with 240 grit, and give the corner cuts a second coat.
   - Prime and paint, keeping paint out of the T-nuts and E-nuts.

From here on, the inside is reached through the woofer's cut-out (Ø205). Both boards were sized to pass through it
with their parts on, fed in along their width.

## 8. Air-tightness check

Do this before the head goes on, with the woofer and radiators mounted (section 10).

1. Feed a 25 Hz tone at a level where the woofer moves a few millimetres.
2. Go round every joint, the posts, the cable guides, the T-nuts and the drivers' flanges. Listen through a cardboard
   tube held to your ear, or feel with a wet fingertip. A leak hisses, or you feel a draught.
3. Seal any leak from inside: through the woofer's cut-out in the top compartment, through a radiator's cut-out in the
   middle one, and through a radiator's cut-out and the lower brace's window in the bottom one.

A second check needs no signal. Push the woofer's cone in about 5 mm by hand and hold it: both radiators move out and
stay there. If you hear a hiss, there is a leak.

## 9. Lining

Line the walls; don't stuff the box, because fibre filling slows the radiators down. The felt goes in during the
glue-up (section 7), compartment by compartment. Glue 10 mm polyester acoustic felt with wood glue on:

- the back below the upper brace, and the top's inner face (round the inner cable guide);
- both sides above the upper brace, keeping 30 mm clear of the aluminium plate's edges, and below the lower brace;
- the floor between the corner blocks.

Leave the following bare:

- the baffle;
- the sides between the braces (the radiators' walls);
- the back above the upper brace (the boards);
- the braces.

This follows Troels Gravesen's practice for vented boxes: felt on the walls, none on the front, the crossover area
kept free. For passive radiators the published advice is only anecdotal: line the walls, and keep material clear of
the radiators. The air budget counts the lining as taking no air.

## 10. Crossover, wiring, drivers and feet

**Order.** The crossover is bought and the boards printed only after the finished speaker has been measured
(`docs/measuring.md`). So fit the drivers first (10.2), then the feet (10.3), then the guards and the head (11), measure,
and come back to 10.1 once the refit has fixed the parts. The boards, with their parts on, pass through the woofer's
cut-out.

### 10.1 Boards

The pictures for this step:

- `box/drawings/B12_wiring_overview.png`: the whole speaker, from the amplifier's cable to each board and driver.
- `box/drawings/B10_wiring_W.png` (board W) and `box/drawings/B11_wiring_C.png` (board C): each board's parts side,
  and its solder side with every joint drawn as one coloured line.
- `box/renders/board_W_parts.png`, `board_W_solder.png`, `board_C_parts.png`, `board_C_solder.png`: the boards with
  their parts on, from both sides.

| Board C, parts side | Board C, solder side |
|---|---|
| ![Board C with its parts](../box/renders/board_C_parts.png) | ![Board C's joints under the board](../box/renders/board_C_solder.png) |

1. Print `XB_GrommetTest` first, then the boards with the hole size that held.
2. **Parts.** Each part sits on its recessed outline, with its value cut into the board beside it. Push its leads
   through the Ø2.5 holes.
   - Coils and capacitors: tie each down with two cable ties through the slots on either side, and put a dab of
     neutral silicone under the heavy coils.
   - Turn each coil the way its outline shows (lying flat, standing, or on edge). The coils are set at right angles
     to each other so that they don't couple.
   - The two 20 W resistors on board C (Rm, Rt) get no ties. They stand 6 mm off the board on their own leads, so
     that their heat goes into the air and not into the plastic. A 6 mm offcut under each one while you solder sets
     the height. Then set a bead of high-temperature silicone (red RTV, rated 250 °C or more) under each end of the
     resistor, from its body down to the board, so that it doesn't hang on its leads alone; the middle stays open to
     the air.
   - **No part on these boards has a polarity.** Coils, resistors and the capacitors (Jantzen ECap are bipolar, Cross
     Caps are film) go in either way round. Only the wires have a polarity: see step 5.
   - **No aluminium foil or tape under the parts.** It conducts, so a lead through the board can short on it. Near a
     coil, aluminium acts as a shorted turn and lowers the coil's value: in Gravesen's tests a cored coil lost 14.5 %
     beside an aluminium plate. Foil is also too thin to spread heat. The parts that get warm are dealt with instead:
     Rm and Rt stand off the board, and Rz sits on its aluminium plate, away from every coil.
3. **Solder under the board** (the side with the feet), along the coloured lines on the lower half of sheets B10 and
   B11. Each line is one joint, named as in the tables below. This is soldering, not welding: use a 60 W iron or more
   for the thick coil wire.
   - **Every run is insulated; only the solder points are bare.** Push each lead through its hole, slide heat-shrink
     over it, bend it along its line, shrink the sleeve and solder the lead's end. Where a lead doesn't reach, bridge
     with insulated solid wire (single core, 1.0 to 1.5 mm²), stripped at its ends only.
   - A dot on a line, with no hole under it, is a tap: the end of one run soldered onto another run of the same joint.
     Leave the sleeve open there, or strip 5 mm of the bridge wire, and solder the end onto it.
   - The coils' leads are enamelled copper, and solder takes only where the enamel is off. Scrape it off wherever you
     cut a lead or solder onto it past its tinned end.
   - Keep every lead and joint within 10 mm of the board's back: the back panel is 16.6 mm away.
   - Runs of different joints stay apart, as drawn: at least 4 mm between their centres, 8 mm between the amplifier's
     + and - runs, which never cross. Where two lines cross (the dashed rings on the sheets), one passes over the
     other in its sleeve, and nothing is soldered there.
4. **Check each board on the bench with a multimeter**, before any wire goes on it. Probe a joint at any of its solder
   points. Touch the probes together first and take that reading off the low values. A capacitor reads open after a
   moment's charging.

   | between | reads about |
   |---|---|
   | IN+ and WOOF+ holes (board W) | 0.3 Ω (L1) |
   | joints W-A and W-B | 0.55 Ω (Lz) |
   | IN+ and IN- holes, on each board | open: no direct path |
   | IN+ hole and joint M1 (board C) | 3.3 Ω (Rm) |
   | IN+ hole and joint T1 | 4.3 Ω (Rt) |
   | joint M2 and the IN- hole | 2.9 Ω (L2) |
   | joint M2 and the W- hole | 0.85 Ω (L3): the mid's hot side goes to its - terminal |
   | joint T2 and the IN- hole | 0.14 Ω (L4) |
   | the IN- hole and the W+ hole; the IN- hole and the T+ hole | 0 Ω: the coax's + terminals go to the black side |
   | the IN+ hole and the W- hole; the IN+ hole and the T- hole | open |

5. **Wires,** with the boards still outside the box.
   - First undo the lever connectors from the measuring and take the woofer out: its eight M4 screws, then lay it face
     down on a cloth in front of the box. Its wires stay on its terminals. Pull the posts' four wires and the coax's
     two cords out through the cut-out.
   - Each hole along a board's top edge takes one wire, and the board names it under the hole.
   - Red is +, black is -, all the way from the amplifier. Each post has two wires, fitted with the posts: the red
     post's two red wires go one to each board's IN+ hole, the black post's two black wires one to each board's IN-
     hole. They run up the middle of the box through the braces' Ø10 holes; above the upper brace, board W's go up
     the right wall and over its top edge, board C's up the left wall (sheet B12).
   - On board W, WOOF+ (red) and WOOF- (black) take the free ends of the woofer's wires, and the two RZ holes take
     Rz's two wires, either way round.
   - Board C takes the coax's two flat twin cords from the head: W (the cone) and T (the tweeter). In each cord, the
     conductor with the stripe or rib (or the red one) is the + one, at both ends. Wire each cord plainly, + to +
     and - to -: the marked conductor goes to the W+ or T+ hole here and to the + terminal on the coax.
   - **Finding a driver's + terminal.** It is marked + or red. If one isn't, touch a 1.5 V battery to the woofer's
     terminals (or the coax cone's) for a moment. When the cone moves out, the battery's + is on the + terminal.
     Never do this on the tweeter. SICA's datasheet shows no terminal markings: check the coax itself, and if its
     tweeter terminals carry no mark, ask the seller.

**Board W (woofer)**

| joint | leads and wires joined |
|---|---|
| W-in | the red wire from the red (+) post (hole IN+), L1 |
| W-A | L1 (other lead), C1, Lz, the red wire to the woofer's + terminal (hole WOOF+) |
| W-B | Lz (other lead), Cz |
| W-C | Cz (other lead), one Rz wire (hole RZ) |
| W-gnd | C1 (other lead), the other Rz wire (hole RZ), the black wire to the woofer's - terminal (hole WOOF-), the black wire from the black (-) post (hole IN-) |

That puts L1 in series with the woofer, C1 across it, and the compensation chain Lz - Cz - Rz across it too.

**Board C (coax)**

| joint | leads and wires joined |
|---|---|
| C-in | the red wire from the red (+) post (hole IN+), Rm, Rt |
| M1 | Rm (other lead), C2 |
| M2 | C2 (other lead), L2, L3 |
| M3 | L3 (other lead), C3, the W cord's plain conductor, to the coax's W (cone) - terminal (hole W-) |
| T1 | Rt (other lead), C4 |
| T2 | C4 (other lead), L4, C5 |
| T3 | C5 (other lead), the T cord's plain conductor, to the coax's T (tweeter) - terminal (hole T-) |
| C-gnd | L2, C3, L4 (other leads), the black wire from the black (-) post (hole IN-), the W cord's marked conductor, to the coax's W (cone) + terminal (hole W+), the T cord's marked conductor, to the coax's T (tweeter) + terminal (hole T+) |

**The coax is wired reversed on purpose.** Both its mid and its tweeter take the network's hot side on their - terminal:
joints M3 and T3 go to the W- and T- holes. "REVERSED ON PURPOSE" is cut into board C. The crossover was fitted with that
polarity; wired normally, the mid and the woofer cancel round 220 Hz. The reversal is made on the board, so the cords
themselves are wired plainly, + to +.

6. **Mount the boards.**
   - Snap a grommet into each foot's tab, from the board's back.
   - Hold board W (the lower one) on its pilots. Drop a 3.0 x 20 screw with an M3 washer down each foot's tube, from
     the board's face, and drive it into the pilot. Tighten until the washer just meets the rubber, no more.
   - The screws carry the board's weight: the board hangs on them, through the thin wall of rubber between each tab
     and its screw. The rubber's two flanges, above and below the tab, keep the board off the screw's head and off the
     panel, so the panel's vibration reaches the parts only through rubber, damped. Overtightened, the flanges squash
     flat and pass it on.
   - Then fit board C above it. Use a long, thin screwdriver through the woofer's cut-out. Board W's lower feet sit
     about 46 mm under the cut-out's lower edge: reach them with the screwdriver at a slant through the opening.
   - Check through the cut-out before the woofer goes back: red post to each board's IN+ hole and black post to each
     IN- hole read 0 Ω, and the red and black posts read about 3.6 Ω: L1 and the woofer's coil (3.3 Ω) in series, since
     every other path is blocked by a capacitor. Open means a wire is off; near 0 Ω means a short.
   - Put the woofer back as in 10.2, step 1: its terminals pointing down, red to +.

### 10.2 Drivers

1. **Woofer.** Connect its wires, WOOF+ and WOOF- (1.5 mm²), to its terminals, red to +. Put foam tape on the back of
   its flange, turn its terminals to point down, and drive eight M4 x 30 into the T-nuts. Tighten crosswise, firmly
   but not hard: the T-nuts sit in MDF.
2. **Radiators.** Each radiator carries 35 g on the M6 thread at the centre of its cone's back. This weight tunes the
   box to 29.6 Hz (section 13). Without it the box tunes to 35.7 Hz and the bass stops about 3 Hz higher.
   - **Make the weight.** An M6 bolt 16 or 20 long (about 6 g), three M6 x 30 x 1.5 body washers (about 7.9 g each)
     and two M6 DIN 9021 washers (about 2.8 g each) come to about 35 g. These masses are estimates: weigh each bolt
     with its washers on a 0.1 g scale and trim with small M6 washers to 35 g. Anything from 30 to 45 g gives the same
     bass, so ±2 g is plenty. Make both weights the same within 0.5 g: the radiators face each other, and their pushes
     on the box cancel only when they are equal.
   - **Keep it small.** In SB's drawing the M6 sits in a centre boss about 33 mm across, ringed by the radiator's rear
     suspension (scaled from the drawing: check it on the part). Use washers no wider than 30 mm, centred on the bolt,
     so that nothing touches the suspension or the basket as the cone moves ±11 mm. SB's own DW50 weight does not fit:
     it is 50 g, takes an M8 bolt and is not listed for this radiator.
   - **Bolt length.** SB gives no depth for the thread. Screw a bolt in by hand until it stops and measure how far it
     went. Choose a bolt that engages at least 6 mm and stops 1 mm short of the bottom.
   - **Lock it.** A drop of medium-strength, removable thread locker on the thread. A loose weight rattles and detunes
     the box.

   Fit each radiator with foam tape and eight M4 x 25.
3. **Battery check.** Hold a 1.5 V cell on the posts, red to +: the woofer's cone moves out. Once the head is on, the
   coax's cones kick in briefly (their capacitors pass only the moment of contact). That is the reversal above, not a
   fault.

### 10.3 Feet

Print the feet and try one first (section 12). Fit them now, before the guards and the head, with the box upside down
on its top on a blanket: the top is the one face with nothing standing proud of it yet.

1. Press the two pads into the pockets in the foot's bottom, hollow sides facing each other. The gel is tacky and the
   pocket holds it sideways: no glue.
2. Glue a steel pin 8 mm deep into the Ø6.1 hole in the foot's top face with epoxy (open the hole with the Ø6.0-6.2
   drill first if the try-out's pin would not go in), and leave it to set. The other 8 mm go into the box's Ø6.5 hole
   without glue. Every foot has its pin at the same place, 20 behind the bolt, so no foot can go on turned round.
3. Put a drop of medium-strength threadlocker on the bolt's thread. Use **M8 x 40** at the back and **M8 x 50** at the
   front, each on its DIN 9021 washer, put through the foot's counterbore from the pads' side.
4. Set the foot on the box's bottom, which now faces up, top face down and its pin in the pin hole, and screw the bolt
   into the E-nut by hand. Tighten with the torque screwdriver to **1.5 Nm**, never by feel: the zinc E-nut pulls out of
   the MDF if it is pulled hard, and printed plastic under a tight bolt slowly gives way. A bolt on the threadlocker holds
   at that torque.
5. Turn the speaker the right way up and stand it on its feet. Check the angle with the gauge held upright on the
   baffle's front face, below the woofer: it should read 2.0° from vertical, leaning back. If it does not, the floor is
   not flat, a pad is not seated, or a foot is on the wrong side of the box (back feet at the back). There is nothing to
   adjust.

## 11. Guards and head

1. **Guard sockets.** Drill through `BX_WooferTemplate` (on the woofer's frame) and `BX_RadiatorTemplate` (on each
   radiator's frame), Ø10 and 13 deep:
   - three on the baffle, at (130, 490.5), (18.1, 669.6) and (241.9, 669.6). The guard's side arms rise 26° (64° from
     straight up), so the upper two stay 7.5 mm clear of the corner cuts and 11.1 from the side edges;
   - four on each side, at (77.1, 236.1), (241.9, 236.1), (77.1, 400.9) and (241.9, 400.9).

   Glue a `BX_Socket` into each and snap the guards on.
2. **Head.** Follow [`head/README.md`](../head/README.md): measure the finished box's width and rebuild the drilling guide
   to it.
   1. Lay `CH_DrillGuide` on the top against the baffle, and drill the four Ø8.5 x 15 E-nut holes through it: at 30
      and 230 from the left edge, and at 116.5 and 206.5 from the front edge.
   2. Fit the E-nuts.
   3. Glue the outer `CH_CableGuide` on the cable hole, and feed the coax's cords down through it to board C.
   4. Seat the head on its gel pads and studs.

## 12. Feet and tilt

The box stands on four printed feet, each on two gel pads, and leans back 2°, so that the coax aims slightly up towards
a seated listener's ears. Over the 259 mm between the front and back feet (centre to centre), 2° takes
259 x tan 2° = 9.0 mm, so the front feet are 9.0 mm taller than the back feet, and the tilt is built into them. Each
foot's top face is 2° off its bottom face, rising towards the front, so it lies flat on the tilted box while the pads lie
flat on the floor. The height of a foot is measured from its bottom face to its top face along the bolt: back feet
29.00 mm, front feet 38.04 mm. A pad stands 1 mm out of its pocket, so the box's underside is 30 mm above the floor at
the back, which is what 771 mm and the tweeter's 906 mm assume.

A foot is a round top 60 across, against the bottom, that flares down to the pads' face, whose outline is 99.5 x 67
(the pads' pockets grown 2 mm). The pads are the project's bean gel pads, their hollow sides facing, and they are the
only thing that touches the floor. The feet's centres sit 51 mm from the side faces; the pads reach to 3.5 mm inside
the side faces, so the speaker tips sideways at about 12.8°, or with about 33 N pushed sideways at the head's top.

**First, measure one bean of the batch you will use.** Pads from another seller may not match 95 x 24 x 2, and the
pockets allow 0.25 mm all round. The pads' sizes are set in `head/layout.py` (`BEAN_L`, `BEAN_W`, `BEAN_WAIST` and
`PAD_T`), and both the head's pocket and the feet's pockets read them: if your beans differ, set them there and rebuild
the feet (and the head) before printing.

Then press one bean under about 4 kg (a full 4 litre bottle of water on a flat board) overnight. Measure its thickness
with a caliper before and after. If it has lost 0.5 mm or more, the pads still carry the box, but with too little margin
against the gel's creep and the four-times load (below). Then give them more: in `box/box_layout.py` set
`FEET['pocket']` to 0.5 and `FEET['h_back']` to 28.5. The pockets are then 0.5 deep and the pads stand 1.5 mm out; the
feet become 28.50 mm (back) and 37.54 mm (front) tall, so the box stays 30 mm up at the back. The holes, bolts and pins
stay. Run `box_layout.py` and `box_drawings.py` again, and rebuild the feet from `box/` with Blender 5.3:

```bash
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ../head/closed_head.blend --python-exit-code 3 --python build_feet.py
```

It writes `box/print/BX_FootBack.stl` and `BX_FootFront.stl` again and checks them; with `--python-exit-code 3` a failed
check ends it with an error, so the old files are never taken for new ones. Print those. Update the feet's numbers in
this guide, their masses (`box/feet_report.json`) and the box's tests with it.

**Printing.** PETG, top face down on the bed, no supports. The body flares out as it rises, never more than 45° from
upright; the pockets and the counterbore open upwards, so the washer's seat prints flat on solid layers; the pin hole's
roof is a 90° cone. In the slicer, put a modifier cylinder Ø29 on the bolt hole, through the foot's full height, with
100 % infill, so the whole washer bears on solid plastic; 30 % infill elsewhere. Printed solid, a back foot is 158 g of
PETG and a front foot 210 g (`box/feet_report.json`); with the 30 % infill they weigh less (the slicer gives the weight at
your settings). Print one back foot first and try it: the two pads must press fully into their pockets and stand 1.0 mm
proud of the foot's face, and the bolt's head, on its washer in the counterbore, must sit below the pads' face (by
design 1.0 mm inside the foot's face: a straight edge laid across the pads must not touch it), and a steel pin must go
8 mm into the Ø6.1 hole in its top face. A printed hole may come out small: if the pin will not go in, open the hole with
a Ø6.0-6.2 drill (the epoxy fills the gap).

**Fitting.** The feet go on before the guards and the head, with the box upside down on its top: section 10.3.

**Load.** The speaker weighs about 28 kg (an estimate: MDF 15 kg, the head 6.6 kg, the drivers and crossover about
7 kg). Each front foot carries about 74 N and each back foot about 63 N. The feet are sized for four times that, about
300 N a foot, for an uneven floor or a knock while the speaker is moved; the plastic carries that at about 0.1 MPa,
far under what PETG takes. What limits a foot is the bolt: hence the large washer, the torque and the threadlocker.

On these feet the tweeter's centre is 906 mm above the floor and the woofer's 674. The tweeter's axis reaches 976 mm at
2 m, 1011 at 3 m and 1029 at 3.5 m.

## 13. Tuning check

The box is tuned to 29.6 Hz by the 35 g on each radiator (10.2). This check shows whether the built box came out there.

**How to measure.** Measure the impedance at the binding posts from 10 to 200 Hz, at a low level: REW's impedance
measurement (an audio interface with two inputs and a reference resistor, as REW's help describes it) or a
ready-made impedance meter.

**What to read.** The bass network across the woofer (Rz, Lz, Cz) flattens the curve, so the box's tuning does not
show as the classic dip between two tall peaks. Look for:

- a peak near 16 Hz (about 14 Ω);
- then the lowest point, near **27.5 Hz** (about 3 Ω);
- then a small bump near 38 Hz (about 4 Ω).

That low point sits 2 Hz below the tuning: with the crossover as listed it reads 27.5 Hz when the box is tuned to
29.6 Hz. The tolerances of the crossover parts move it by less than 0.2 Hz. A second dip near 52 Hz belongs to the bass
network, not to the box: ignore it.

**What to do.**

- Within ±1 Hz of 27.5 Hz, leave it as it is.
- Too high: add mass. Too low: take some off. About 9 g on each radiator moves the low point by 1 Hz (adding lowers
  it). Change both radiators by the same amount.
- A box 1 L smaller raises it by about 0.2 Hz.

**Woofer alone (optional).** Measured at the woofer's own terminals, with nothing else connected, the classic shape
shows: peaks near 19 and 45 Hz (26 to 30 Ω), with the dip between them at 29.4 Hz.

**Rub check.** Play a 25 to 35 Hz tone, fairly loud, and listen at each radiator for scraping or rattling. The weights
hang on a horizontal axis.

## 14. Why it is built this way

The rulings behind these sizes are recorded in the working plan
`docs/superpowers/plans/2026-12-23-box-and-crossover-board.md`, which is kept with the working notes and is not part
of the public copy. These are the ones that matter for building:

- **The box's height comes from the 50 L of net air.** It was 750 tall, then 760 when the corner blocks took 0.55 L,
  then 771 when the walls went from 18 to 19 mm (owner). The woofer and the boards are placed from the top, so each
  added height went in below them.
- **The corner cuts sit on backing blocks.** The cut's plane passes 11.5 inside the box's inner corner, so without a
  block it would open the box. 40 x 40 rather than the floor's 60 x 60: 60 would reach over the woofer's cut-out and
  onto its top T-nuts.
- **T-nuts, not wood screws.** Wood screws in MDF strip after the drivers have been taken out twice.
- **The screws clamp the glue; they are not the joint.** A bead of sealant on every inside joint makes it airtight.
- **The braces stop at the drivers.** The upper brace's top face sits 303.5 below the top, a height of its own: it
  was set just under the woofer's lowest T-nuts when the woofer sat 55 mm lower, and stayed when the woofer moved up
  (the woofer's cut-out ends 64 above it), so the radiators, the boards and the heat sink kept their places. The
  radiators sit between the braces with 6 mm round their keep-out. The lowest panel resonance
  is 426 Hz, close to an octave above the 220 Hz crossover. The calculation treats the panel edges as simply
  supported, so the real figure is higher.
- **The 2° tilt costs nothing at the crossover.** It moves the coax 10 mm back from the woofer as seen from the
  front, which is 2.3° of phase at 220 Hz.
- **Rz goes on aluminium, away from the coils.** A long 100 W sine at 50 Hz turns up to 66 W into heat in it; music
  at 10 W, about 1 W. Don't run long full-power sine tests. Every coil is at least 50 mm from the plate.

### Sources

- MDF stiffness and density for the panel resonances: Dettmer and Smith 2015, BioResources 10(3) 6032-6043, Table 2
  (bending modulus 2.7-3.5 GPa, density 664-714 kg/m³):
  <https://bioresources.cnr.ncsu.edu/BioRes_10/BioRes_10_3_6032_Dettmer_S_Prop_Compar_North_American_Manuf_MDF_Pt2_7080.pdf>
- The simply supported plate's first mode, f = (π/2) √(D/m) (1/a² + 1/b²): Steinberg, *Vibration Analysis for
  Electronic Equipment*, as used in Audioholics' article on cabinet noise:
  <https://audioholics.com/loudspeaker-design/lowering-mechanical-noise-floor-in-speakers>
- Bracing and lining practice: Troels Gravesen, *Tips and ideas* <http://www.troelsgravesen.dk/tips.htm>; Rod Elliott
  (ESP), *Enclosures* <https://sound-au.com/articles/enclosures.htm>.
- Drill sizes: Accu-Components' M8 x 20 zinc insert (11 mm)
  <https://accu-components.com/us/threaded-inserts-for-wood/649060-HCSTI-M8-20-14-5-BZP>; McMaster-Carr's M4
  four-prong tee nuts (5.6 mm) <https://www.mcmaster.com/tee-nuts/thread-size~m4/>.
