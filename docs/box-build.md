# Building the box (one pair)

The box is a 19 mm MDF column, 260 wide, 360 deep and 771 tall, with a 22 mm front panel and two window braces inside.
The woofer goes in the front, near the top. A passive radiator goes on each side, between the braces. The crossover sits
on two printed boards on the inside of the back, and the printed head sits on top. On its rubber feet the box stands
801 mm tall at the back and leans back 2° (the owner's choice), because the front feet stand 9.0 mm further out. The
tweeter's centre, 95 mm above the box top, is then 906 mm above the floor, and its axis rises to about 1.01 m at 3 m,
seated ear height. This guide gives every cut, hole, screw and glue step for one box; build the pair side by side.

Every number here comes from `box/box_layout.py` (the single source of the box's sizes) and `box/board_layout.py`
(the crossover boards). The program writes the full hole and screw tables into
[`box/drawings/B00_tables.md`](../box/drawings/B00_tables.md), and the dimensioned sheets into
[`box/drawings/box_drawings.pdf`](../box/drawings/box_drawings.pdf) (B01-B09). If this text and the drawings ever
differ, go by the drawings: they are regenerated from the program, and this text is not. The 3D model of the whole
speaker is [`box/assembly.glb`](../box/assembly.glb); it opens in Windows 3D Viewer or any glTF viewer.

All sizes are in millimetres. "From the left edge" means seen from the front unless the step says otherwise.

## 1. What you are building

| | |
|---|---|
| Outer size | 260 wide x 360 deep x 771 tall (801 on the feet at the back; leaning back 2°) |
| Panels | 19 mm MDF; the front panel (baffle) 22 mm MDF |
| How the panels meet | top and bottom cover everything; the baffle and back cover the sides' front and back edges; the sides stand between them |
| Inside | 222 x 319 x 733 |
| Air | 51.91 L inside, 50.05 L net (the air budget below; target 50 L) |
| Braces | two window frames, 19 mm, glued to all four walls: the upper one's top face 303.5 below the top, the lower one's 544.5 below the top |
| Woofer | SB Acoustics SB23CACS45-4, centre 192 below the top, on 8 M4 T-nuts |
| Passive radiators | 2 x SB Acoustics SB20PFCR-00 with 35 g added on each, one per side, centres 433.5 below the top and 181.5 behind the front face, on 8 M4 T-nuts each |
| Crossover | board W (woofer) and board C (coax) on the back's inner face above the upper brace; the 50 W resistor Rz on an aluminium plate on the right side |
| Feet | 4 rubber-metal buffers Ø50 x 30 with M8 studs, in zinc M8 E-nuts 20 long, over two glued 19 mm MDF squares in each inner corner of the floor; the front pair 9.0 mm further out for a 2° backward tilt (section 12) |
| Binding posts | 2 through Ø4.5 holes in the back, 100 above the bottom face, red (+) on the right seen from behind |

![The whole speaker](../box/renders/assembly_front_three_quarter.png)

### Air budget

The bass was designed for 50 L of net air. That is the space inside the walls, less everything that stands in it,
plus the air in the drivers' cut-outs. `box/box_layout.py` keeps this budget (its `displacement_ledger()`), and
`box/build_box.py` measures the braces, boards and corner blocks again as solids in the 3D model and fails if the two
disagree.

| item | litres | how |
|---|---|---|
| inside the walls | 51.910 | 222 x 319 x 733 |
| two window braces | -1.254 | each 222 x 319 x 19 less its window 152 x 249 with R6 corners: (70 818 - 37 817) mm² x 19 = 0.627 L |
| corner blocks under the feet | -0.547 | 4 stacks of 2 x 60 x 60 x 19 |
| crossover parts | -0.681 | each stocked part's own size (`analysis/parts_bom.json`) |
| crossover boards | -0.248 | the two printed boards with their ribs and feet |
| hot resistor on its plate | -0.093 | plate 140 x 150 x 3, plus the resistor |
| inner cable guide | -0.015 | its outline |
| wires, posts' studs, screws | -0.040 | estimate |
| woofer | +0.179 | its Ø205 x 22 cut-out holds 0.726 L of air, and its motor, basket arms, cone and rim behind the baffle's front take 0.547 L (SB's 3D model) |
| two radiators | +0.838 | each Ø190 x 19 cut-out holds 0.539 L, and the radiator's parts inside take 0.12 L |
| felt lining, sealant | 0 | not counted: the felt's fibre takes 0.1-1 L (2-20 % of its volume, by type) but makes the air behave slightly larger, and the sealant fillets take about 0.1-0.2 L; together at most about 0.2 Hz of tuning |
| **net** | **50.049** | |

A box 1 L smaller tunes about 0.2 Hz higher, so the estimates in this budget hardly matter. The added mass on the
radiators sets the tuning (section 13).

## 2. Materials (one box; double everything for the pair)

### Wood and glue

| item | quantity | note |
|---|---|---|
| MDF 19 mm | half of one 2440 x 1220 sheet | the pair's walls, braces and the 16 corner blocks all come from one sheet (drawing B08) |
| MDF 22 mm | one piece 260 x 733 | the baffle; one 1220 x 610 piece makes both baffles |
| wood glue, PVA, D3 | about 250 ml | all glued joints, the corner blocks |
| sealant, acrylic or polyurethane | one cartridge | a bead along every inside joint, the posts, the T-nuts, the cable guide |
| epoxy, 5-minute | small pack | under the T-nuts' flanges, on the E-nuts' threads |
| wood filler, primer, paint | as needed | screw heads and edges |

### Screws and fittings

| item | quantity | where |
|---|---|---|
| chipboard screw 4.0 x 50, countersunk | 60 | panel joints (48) and braces (12); positions in B00 and on each sheet |
| T-nut M4, four prongs, barrel 8 long, flange Ø16 | 24 | woofer 8, radiators 2 x 8, pressed into Ø5.6 holes from inside (McMaster gives 5.6 for M4; check yours in the off-cut) |
| socket-head screw M4 x 30 (DIN 912) | 8 | woofer: through its flange (8.5) and the foam tape into the baffle (22), the screw takes 4.5 mm of the T-nut's 8 mm barrel with the tape uncompressed and about 6 with it squeezed, at least the screw's own diameter either way |
| socket-head screw M4 x 25 (DIN 912) | 16 | radiators: flange 6.5 + tape + side 19, the same 4.5-6 mm in the barrel |
| closed-cell foam tape 3 x 10 | about 2.2 m | gasket under the woofer's and radiators' flanges |
| rubber-metal buffer Ø50 x 30, M8 stud 20 long (up to 28 fits), one side rubber | 4 | the feet (owner's choice) |
| zinc alloy E-nut M8, 20 long | 4 | in the bottom, from outside |
| nut M8 (6.5 thick) and washer M8 (1.6) | 2 each | lock the front feet against the bottom |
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
| cable ties 2.5 wide | 40 | through the boards' slots |
| felt 10 mm | about 0.6 m² | wall lining (section 9) |

### Printed parts (PETG)

| file | quantity | what |
|---|---|---|
| `box/print/XB_GrommetTest.stl` | 1 | print first: tabs with 3.6 / 3.8 / 4.0 holes; snap a grommet into each and keep the size that holds without tearing (the boards use 3.8) |
| `box/print/XB_BoardW.stl` | 1 | board W, 210 x 106, face down, no supports, 134 g |
| `box/print/XB_BoardC.stl` | 1 | board C, 210 x 144, face down, no supports, 174 g |
| `head/print/CH_CableGuide.stl` | 2 | one glued on each face of the top, around the cable hole |
| `head/print/CH_DrillGuide.stl` | 1 | guides the drill for the head's studs |
| `box/print/BX_WooferGuard.stl` (1), `BX_RadiatorGuard.stl` (2), `BX_Socket.stl` (11), `BX_WooferTemplate.stl`, `BX_RadiatorTemplate.stl` | as listed | the driver guards, their sockets and drilling templates (design: docs/superpowers/specs/2026-12-19-driver-guards-design.md) |

### Crossover parts (one box)

From `analysis/parts_bom.json`; the values were rounded to stocked parts and the response checked again with them
(chart `analysis/charts/19_stocked_parts.png`).

| part | value | item(s) | board |
|---|---|---|---|
| L1 | 5.6 mH | Jantzen P-core 1.4 mm 000-5176 (Jantzen's name: Iron Core Coil With Discs) | W |
| C1 | 180 µF | Mundorf ECap 63 V 180 µF | W |
| Lz | 15 mH | Jantzen P-core 1.4 mm 000-5241 (Iron Core Coil With Discs) | W |
| Cz = Cza + Czb | 607 µF | Mundorf ECap 63 V 560 µF + JB bipolar 100 V 47 µF, in parallel | W |
| Rz | 3.3 Ω 50 W | Arcol HS50 | aluminium plate |
| Rm = Rma + Rmb | 6.1 Ω | Monacor LSR-10 3.9 Ω + 2.2 Ω, in series | C |
| C2 | 150 µF | Mundorf ECap 63 V 150 µF | C |
| L2 | 4.0 mH | Jantzen air 1.4 mm 1099 | C |
| L3 | 0.82 mH | Jantzen air 1.0 mm 000-1676 | C |
| C3 = C3a + C3b | 5.17 µF | Monacor MKP 250 V 4.7 µF + Audaphon MKP 400 V 0.47 µF, in parallel | C |
| R3 | 0.47 Ω | 5 W cement | C |
| Rt | 3.9 Ω | Monacor LSR-10 3.9 Ω | C |
| C4 = C4a + C4b | 1.72 µF | Monacor MKP 250 V 1.5 µF + Audaphon MKP 400 V 0.22 µF, in parallel | C |
| L4 | 0.22 mH | Intertechnik air 1.4 mm I-0050 | C |
| C5 | 12 µF | Monacor MKP 250 V 12 µF | C |

The speaker's impedance falls to 2.9 Ω near 27 Hz. Use an amplifier rated for 4 Ω loads that stays stable below that.

## 3. Tools

- A table saw or track saw: square, repeatable cuts are what make the box airtight.
- A router with a circle jig and a 6-8 mm spiral bit for the round cut-outs, and a straight bit with a guide bush or
  bearing for the brace windows.
- A drill with a depth stop, bits Ø2, 3, 4.5, 5.6, 8.5, 9, 10, 11 and 12, and a countersink.
- A digital angle gauge (or a phone's level) for the tilt.
- Clamps: at least six that open to 800 mm. A large square.
- A soldering iron of 60 W or more (for the coils' 1.4 mm wire), solder, heat-shrink, a multimeter.
- For the tuning check (section 13): a measurement interface with REW, a DATS, or a similar impedance meter.

## 4. Cutting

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

Drawing B08 lays the pair's 19 mm parts on one 2440 x 1220 sheet:

1. Rip strip 1 at 733 wide, along the sheet's 2440 length. Cross-cut it into four sides of 319 and two backs of 260.
2. Rip strip 2 at 360 wide. Cross-cut it into four caps (tops and bottoms) of 260 and four braces of 222. Then rip the
   braces to 319, on the same fence setting as the sides' width.
3. The off-cut is about 120 mm wide. Rip one 60 mm strip from it and cross-cut the 16 corner blocks (60 x 60, about
   1010 mm of the strip). Keep the rest for test pieces: try the router jig, a T-nut, a guard socket and an E-nut in it
   before touching the real panels.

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

1. **Woofer cut-out Ø205**, centre 130 from the left edge and 560 from the bottom edge. Rout it in three or four passes
   with the circle jig, the panel screwed to a sacrificial board.
2. **Eight Ø5.6 holes for the woofer's T-nuts**, through, on a Ø219 circle round the same centre. The first is 22.5°
   clockwise from straight up, the rest every 45°, so no hole sits on the level line and none on a guard socket.
   Positions (u from the left edge, v from the bottom edge): (171.9, 661.2), (231.2, 601.9), (231.2, 518.1),
   (171.9, 458.8), (88.1, 458.8), (28.8, 518.1), (28.8, 601.9), (88.1, 661.2). Check them against the woofer itself:
   lay it on the cut-out with its terminals pointing down.
3. **Press the T-nuts in from the inner face.** Turn each so that no prong points at the cut-out: the flanges reach
   to 1 mm inside its edge, and the prongs land on a 4 mm web. Put a drop of epoxy under each flange, then pull it home
   with an M4 screw and a large washer from the front. Leave the guard sockets for later (section 11).
4. **Twelve screw holes** for the joints into the sides: Ø4.5 through, countersunk on the front, 9.5 from each side edge,
   at 40, 170.6, 301.2, 431.8, 562.4 and 693 from the bottom edge.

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
2. **Sixteen screw holes**, Ø4.5, countersunk on the outer face. Twelve go into the sides, 9.5 from each side edge at the
   same heights as the baffle's. Four go into the braces, at (59, 198), (201, 198), (59, 439) and (201, 439) seen from
   behind.
3. **Inner face: eight Ø2 pilots, 14 deep**, for the boards' feet. They sit at 35 and 225 from the left edge (seen
   from the front), and at 466.5 and 552.5 (board W) and 584 and 708 (board C) from the bottom edge. Better: hold each
   printed board on its outline and mark through its own foot holes. Board W's bottom edge is 456.5 above the back's
   bottom edge and board C's is 574; both boards are 25 in from the panel's side edges.

### 5.4 Top, drawing B02

1. **Cable hole Ø12**, through, 130 from the left edge and 280.3 from the front edge.
2. **Twelve screw holes**, Ø4.5, countersunk on the outer face:
   - into the baffle: 11 from the front edge, at 40, 130 and 220 from the left edge;
   - into the back: 9.5 from the back edge, at the same three positions;
   - into the sides: 9.5 from each side edge, at 62, 181.5 and 301 from the front edge.
3. The head's four M6 E-nuts are drilled later, through `CH_DrillGuide`, on the finished box (section 11).

### 5.5 Bottom and corner blocks, drawing B03

1. **Twelve screw holes**, as the top's, countersunk on the outer (under) face.
2. **Corner blocks.** Glue two 60 x 60 squares on top of each other, then glue each stack on the bottom's inner face
   in the corner that the walls will make, 1 mm in from the walls' lines so that no block can stop a wall seating:
   20 to 80 from a side edge, 23 to 83 from the front edge at the front, and 20 to 80 from the back edge at the back.
   The blocks go inside the box; only the rubber feet are outside. Clamp for an hour.
3. **Feet, drilled from outside once the glue has set**, at 49 and 211 from the left edge and at 52 and 311 from the
   front edge, each within 1 mm of its block's centre:
   - Ø9, 32 deep: through the bottom and 13 into the block, so that a stud up to 28 long goes fully in (the drill's
     point takes the last 2.7 mm). The bore ends 25 under the block's top.
   - Ø11, 20 deep: the E-nut's bore. The E-nut is 20 long against the bottom's 19, so its last millimetre sits in the
     block. Accu-Components and McMaster both give Ø11 for an M8 x 20 zinc insert; try one in the off-cut first.
   - Screw the E-nut in flush with a hex key, a little epoxy on its thread.

### 5.6 Braces (two), drawing B07

1. **Window 152 x 249** in the middle of each 222 x 319 brace, leaving rails 35 wide all round, inner corners R6. Rout it
   along clamped straight-edges with a 12 mm straight bit, in three passes. A jigsaw cut cleaned up with the router also
   works.
2. **Wire hole Ø10** through the back rail, on the middle: 111 from either side edge and 17.5 from the back edge. The
   binding posts' wires pass up through both braces here.

## 6. Dry fit

Clamp the bottom, the back, both sides, both braces and the baffle together without glue, with the top laid on.
Check that:

- the diagonals of the front and of each side are equal (within 1 mm);
- the braces slide in without forcing and touch all four walls;
- the woofer sits in its cut-out with its holes on the T-nuts, and each radiator in its side.

## 7. Glue-up (in this order)

Wipe off squeezed-out glue inside with a damp cloth before it sets: dried glue beads take up air and can buzz. Keep
felt and sealant off the glue lands, the strips where a brace, the baffle or the top will be glued.

The box is closed one compartment at a time, from the bottom up, while its front is still open. Finish everything in
a compartment before the brace above it goes in. Afterwards the only ways in are the woofer's cut-out (top
compartment) and the radiators' cut-outs (middle compartment, and through the lower brace's window the bottom one).

1. **Back and sides on the bottom.** Glue the bottom edges of the back and both sides, and the sides' back edges. Stand
   them on the bottom: the back flush with the bottom's back edge, the sides flush with its side edges. Screw through the
   back into the sides (12 screws), and through the bottom into the sides and the back (9 of its 12; the three at the
   front go into the baffle later). Drill a Ø3 pilot into every edge, on the middle of its thickness. Check square.
2. **Bottom compartment, through the open front.**
   - Fit the binding posts. Each post takes two wires, one to each board: 0.8 m to board W and 1.0 m to board C, red
     on the red post and black on the black one, four wires in all. Seal round the posts on the inside, and coil the
     wires up out of the top.
   - Run a bead of sealant along the floor's joints with the back and the sides, up the back's two corners to the
     lower brace's position, and round each corner block.
   - Glue felt (section 9) on the floor between the blocks, and on the back and the sides below the lower brace's
     position. Stop it
     25 mm short of the front edges, where the baffle is glued, and 5 mm under the brace's position.
3. **Lower brace.** Thread the four post wires up through its wire hole. Glue its side and back edges and rest it on
   two spacers 188.5 tall standing on the floor between the corner blocks: its underside is then 207.5 above the box's
   bottom face and its top face 226.5. Screw through each side (2) and the back (2). Take the spacers out through the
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
   - Glue felt on the sides above the upper brace, 30 mm clear of the plate's edges. The back above the upper brace
     stays bare for the boards.
7. **Baffle.** Glue the sides' front edges, both braces' front edges and the bottom's front strip. Set the baffle on the
   bottom, flush with the sides. Screw through the baffle into the sides (12), and through the bottom into the baffle
   (3). Then seal the baffle's inside joints: in the top compartment from the open top, in the middle one through a
   radiator cut-out, and in the bottom one through a radiator cut-out and the lower brace's window. For that one, push
   a 300 mm length of 8 mm tube over the sealant cartridge's nozzle.
8. **Top.** Glue one `CH_CableGuide` to the top's inner face first, its bore over the cable hole and its W and T marks
   as head/README shows. Put sealant on its lip: it also seals the hole. Glue felt on the top's inner face round it,
   clear of the glue lands. Glue the top edges of the sides, back and baffle, lay the top on, flush all round, and
   screw through it into all four walls (12 screws). Check that the cable guide's bore still lines up with the hole.
   Seal the top's inside joints through the woofer's cut-out.
9. **Finish.** Fill the screw heads and any gaps, then sand.
   - If you round the edges, leave the top's front and side edges sharp where the drilling guide's lips bear on them,
     so that the guide stays seated.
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

## 10. Crossover, wiring and drivers

### 10.1 Boards

1. Print `XB_GrommetTest` first, then the boards with the hole size that held.
2. Each part sits on its recessed outline, with its value cut into the board beside it. Push its leads through the
   Ø2.5 holes, tie it down with two cable ties through the slots on either side, and put a dab of neutral silicone
   under the heavy coils. Turn each coil the way its outline shows (lying flat, standing, or on edge): the coils are
   set at right angles to each other so that they don't couple.
3. Solder under the board (the side with the feet), along the routes below. Each row is one joint of the leads named.
   Bend the leads along the board to reach each other, or bridge with offcuts of solid wire. Insulate long runs with
   heat-shrink.

**Board W (woofer)**

| joint | leads and wires joined |
|---|---|
| W-in | wire from the red (+) post, L1 |
| W-A | L1 (other lead), C1, Lz, the wire to the woofer's + terminal (WOOF+) |
| W-B | Lz (other lead), Cza, Czb |
| W-C | Cza (other lead), Czb (other lead), one Rz wire |
| W-gnd | C1 (other lead), the other Rz wire, the wire to the woofer's - terminal (WOOF-), wire from the black (-) post |

That puts L1 in series with the woofer, C1 across it, and the compensation chain Lz - Cz - Rz across it too.

**Board C (coax)**

| joint | leads and wires joined |
|---|---|
| C-in | wire from the red (+) post, Rma, Rt |
| M1 | Rma (other lead), Rmb |
| M2 | Rmb (other lead), C2 |
| M3 | C2 (other lead), L2, L3 |
| M4 | L3 (other lead), C3a, C3b, the coax mid's hot cord (to its - terminal) |
| M5 | C3a (other lead), C3b (other lead), R3 |
| T1 | Rt (other lead), C4a, C4b |
| T2 | C4a (other lead), C4b (other lead), L4, C5 |
| T3 | C5 (other lead), the coax tweeter's hot cord (to its - terminal) |
| C-gnd | L2, R3, L4 (other leads), wire from the black (-) post, the coax mid's return cord (to its + terminal), the coax tweeter's return cord (to its + terminal) |

**The coax is wired reversed on purpose.** Both its mid and its tweeter take the network's hot side on their - terminal
(the note "W,T HOT TO -" is cut into board C). The crossover was fitted with that polarity; wired normally, the mid and
the woofer cancel round 220 Hz.

4. **Check with a multimeter before anything is connected:**

   | between | reads about |
   |---|---|
   | red post and WOOF+ | 0.3 Ω (L1) |
   | W-A and W-B | 0.6 Ω (Lz) |
   | the two Rz wires | 3.3 Ω |
   | red post and M2 | 6.1 Ω (Rm) |
   | red post and T1 | 3.9 Ω (Rt) |
   | M3 and the black post | 0.7 Ω (L2) |
   | red and black posts | open: no direct path |

5. **Mount the boards.**
   - Snap a grommet into each foot's tab, from the board's back.
   - Hold board W (the lower one) on its pilots and drive a 3.0 x 20 screw with an M3 washer through each foot, from
     the board's face. Tighten until the washer just meets the rubber, no more: the rubber carries the board, and the
     screw only holds it there.
   - Then fit board C above it. Use a long, thin screwdriver through the woofer's cut-out.

### 10.2 Drivers

1. **Woofer.** Connect its wires, WOOF+ and WOOF- (1.5 mm²), to its terminals, red to +. Put foam tape on the back of
   its flange, turn its terminals to point down, and drive eight M4 x 30 into the T-nuts. Tighten crosswise, firmly
   but not hard: the T-nuts sit in MDF.
2. **Radiators.** Weigh each added mass to 35 g (an M6 bolt and washers) and screw it into the radiator's rear thread.
   Fit each with foam tape and eight M4 x 25.
3. **Battery check.** Hold a 1.5 V cell on the posts, red to +: the woofer's cone moves out. Once the head is on, the
   coax's cones kick in briefly (their capacitors pass only the moment of contact). That is the reversal above, not a
   fault.

## 11. Guards and head

1. **Guard sockets.** Drill through `BX_WooferTemplate` (on the woofer's frame) and `BX_RadiatorTemplate` (on each
   radiator's frame), Ø10 and 13 deep:
   - three on the baffle, at (130, 435.5), (28, 631.4) and (232, 631.4);
   - four on each side, at (77.1, 236.1), (241.9, 236.1), (77.1, 400.9) and (241.9, 400.9).

   Glue a `BX_Socket` into each and snap the guards on.
2. **Head.** Follow [`head/README.md`](../head/README.md): measure the finished box's width and rebuild the drilling guide
   to it.
   1. Lay `CH_DrillGuide` on the top against the baffle, and drill the four Ø8.5 x 15 E-nut holes through it: at 30
      and 230 from the left edge, and at 115.3 and 205.3 from the front edge.
   2. Fit the E-nuts.
   3. Glue the outer `CH_CableGuide` on the cable hole, and feed the coax's cords down through it to board C.
   4. Seat the head on its gel pads and studs.

## 12. Feet and tilt

The box leans back 2°, so that the coax aims slightly up towards a seated listener's ears. Over the 259 mm between
the front and back feet (centre to centre), 2° takes 259 x tan 2° = 9.0 mm. If the feet were 300 apart it would
take 10.5.

1. **Back feet:** screw them fully into their E-nuts, until the buffer's metal plate sits on the bottom.
2. **Front feet:** first run an M8 nut and a washer onto each stud, down against the buffer's plate. Then screw the
   foot in until 9.0 mm of stud shows between the bottom and the buffer's plate. From fully in, that is 7.2 turns out
   (the M8 thread's pitch is 1.25). 11 mm of thread stays in the E-nut.
3. Run the nut and washer up to the bottom and tighten them gently. They lock the foot and fill 8.1 of the 9.0 mm.
   Pulled hard, the nut would draw the zinc E-nut out of the MDF.
4. Check the angle with the gauge held upright on the baffle's front face, below the woofer: it should read 2.0° from
   vertical, leaning back. Half a turn on both front feet changes it by 0.14°.

Tilted, the tweeter's centre is 906 mm above the floor and the woofer's 620. The tweeter's axis reaches 976 mm at
2 m, 1011 at 3 m and 1029 at 3.5 m.

## 13. Tuning check

Measure the speaker's impedance from 10 to 200 Hz. In the bass it shows two peaks. The low point between them is the
box's tuning. It should be 29.6 Hz with 35 g on each radiator.

- Adding 1 g to each radiator lowers it by about 0.13 Hz (each radiator moves 76.7 g of its own, plus the 35 g
  added).
- A box 1 L smaller raises it by about 0.2 Hz.

Within ±1 Hz of 29.6, leave it as it is.

## 14. Why it is built this way

The rulings behind these sizes are recorded in the working plan
`docs/superpowers/plans/2026-12-23-box-and-crossover-board.md`, which is kept with the working notes and is not part
of the public copy. These are the ones that matter for building:

- **The box's height comes from the 50 L of net air.** It was 750 tall, then 760 when the corner blocks took 0.55 L,
  then 771 when the walls went from 18 to 19 mm (owner). The woofer and the boards are placed from the top, so each
  added height went in below them.
- **T-nuts, not wood screws.** Wood screws in MDF strip after the drivers have been taken out twice.
- **The screws clamp the glue; they are not the joint.** A bead of sealant on every inside joint makes it airtight.
- **The braces stop at the drivers.** The upper brace sits under the woofer's cut-out and 2 mm under its lowest
  T-nuts' flanges, and the radiators sit between the braces with 6 mm round their keep-out. The lowest panel resonance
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
