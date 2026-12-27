# Building the box (one pair)

**New to this? Start with the [easy guide](easy-guide.md):** the same build in 12 plain steps with pictures. This page has every detail.

The box is a 19 mm MDF column, 260 wide, 360 deep and 774 tall, with a 22 mm front panel and two cross braces inside.
The woofer goes in the front, near the top, and the two upper front corners are cut off at 45 degrees. A passive
radiator goes on each side, between the braces. The crossover lies on one printed board on the floor of the bottom
compartment, with its 50 W resistor on an aluminium plate on the baffle beside it, and the printed head sits on top.
The box stands on four printed feet on gel pads, whose pads reach 20 mm past the side faces, and leans back 4° (the
owner's choice, 2026-12-27; 2° before), because the front feet are 20.70 mm taller. The tweeter's centre, 95 mm above the box top, sits
905 mm above the floor, and its axis rises to about 1.12 m at 3 m: seated ears at 1.0 m are 2.2° below it, which changes
the sound by under 0.3 dB (modelled). This guide gives every cut,
hole, screw and glue step for one box; build the pair side by side.

**The right side stays off until the crossover is in.** The crossover can only be bought once the finished speaker
has been measured (`docs/measuring.md`), and it can only go in through an open side. So the right side (seen from the
front) is screwed on dry, with M4 machine screws into threaded inserts, for the glue-up and for the measuring, and
glued for good, with slow epoxy, only after the board is in and checked. After that, nothing on the board can be
reached again.

**The box's height, 774 mm, is final.** The feet hold the box 15.80 mm above the floor at the back, which puts the
tweeter at 905 (section 12).

Every number here comes from `box/box_layout.py` (the single source of the box's sizes), `box/board_layout.py` (the
crossover board) and `box/board_wiring.py` (its wires). The program writes the full hole and screw tables into
[`box/drawings/B00_tables.md`](../box/drawings/B00_tables.md), and the dimensioned sheets into
[`box/drawings/box_drawings.pdf`](../box/drawings/box_drawings.pdf) (B01 to B08, with B03b and B04b for the inner
faces of the bottom and the baffle). If this text and the drawings ever differ, go by the drawings: they are
regenerated from the program, and this text is not. The board's layout is drawn on sheet B09, its wiring on B10 (the
board) and B11 (the bottom compartment with every run) (section 10.1). The 3D model of the whole speaker is
[`box/assembly.glb`](../box/assembly.glb); it opens in Windows 3D Viewer or any glTF viewer.

All sizes are in millimetres. "From the left edge" means seen from the front unless the step says otherwise.

### The order of the build

1. Cut and machine the panels, and dry-fit them (sections 4 to 6).
2. Glue up the box with the right side screwed on dry (section 7).
3. Make the corner cuts with the right side still on, then take it off (section 7, steps 10 and 11).
4. Fit the drivers, the feet, the guards and the head, and a temporary pair of wires from the posts (10.2, 10.3, 11).
5. Screw the right side on with the 16 screws that the feet and the head leave reachable, and tape its seams (10.4).
6. Check the box for leaks and the side for tightness (section 8), and measure (`docs/measuring.md`).
7. The crossover is refitted to the measurements. Buy its parts and print the board.
8. Take the right side off; fit the board, Rw and the wiring (10.1).
9. Screw the side on dry again and check the finished speaker before gluing (10.5).
10. Glue the side for good with slow epoxy, check for leaks again, and finish the box (10.6).
11. Put the drivers, guards and head back, and check the tuning (section 13).

## 1. What you are building

| | |
|---|---|
| Outer size | 260 wide x 360 deep x 774 tall; leaning back 4° |
| Panels | 19 mm MDF; the front panel (baffle) 22 mm MDF |
| How the panels meet | top and bottom cover everything; the baffle and back cover the sides' front and back edges; the sides stand between them. A side is therefore a plug: the right one goes on last, into a fixed frame |
| Inside | 222 x 319 x 736 |
| Air | 52.12 L inside, 49.45 L net (the air budget below; target 50 L) |
| Braces | two cross braces, 19 mm, glued to all four walls, each with a "+" of two bars 25 wide between four windows: the upper one's top face 303.5 below the top, the lower one's 544.5 below the top |
| Woofer | SB Acoustics SB23MFCL45-4, centre 137 below the top (232 under the coax's axis), its frame flush with the front in a recess Ø235 and 10 deep, on 8 M4 T-nuts |
| Corner cuts | the two upper front corners sawn off at 45°, 80 along each of the three edges, each backed inside by a backing block: two glued 19 mm MDF squares 40 x 40 (section 7) |
| Passive radiators | 2 x SB Acoustics SB20PFCR-00 with 35 g added on each, one per side, centres 433.5 below the top and 181.5 behind the front face, on 8 M4 T-nuts each, flush in recesses Ø219 x 8 |
| Crossover | one printed board, 210 x 250, lying face up on the floor of the bottom compartment on six feet (four on the corner blocks, two on the floor); the 50 W resistor Rw on an aluminium plate on the baffle's inner face beside it |
| Feet | 4 printed feet, one at each corner and lettered for it, each on two gel pads that reach 20 mm past the side face, held by one M8 bolt into a zinc M8 E-nut 20 long, 32 in from the side face and from the front or back face, over two glued 19 mm MDF squares in each inner corner of the floor; a steel pin in each stops it turning; the front pair 20.70 mm taller for a 4° backward tilt (section 12) |
| Binding posts | 2 through Ø4.5 holes in the back, 100 above the bottom face, red (+) on the right seen from behind |
| The right side | screwed on dry until the crossover is in, its 22 M4 screws in threaded inserts, then glued with slow epoxy (10.6) |
| Threaded inserts | wherever a screw went straight into the MDF: the board's six feet (M3), the right side's 22 screws, Rw's plate and the cable-tie mounts (M4) |

![The whole speaker](../box/renders/assembly_front_three_quarter.png)

![The box with its left side off: the cross braces, the right radiator, the board on the floor beside Rw's plate, the feet](../box/renders/assembly_cutaway_left_side_off.png)

### Air budget

The bass was designed for 50 L of net air. That is the space inside the walls, less everything that stands in it,
plus the air in the drivers' cut-outs. `box/box_layout.py` keeps this budget (its `displacement_ledger()`, written to
`box/box_report.json`), and `box/build_box.py` measures the braces, the board, the corner blocks and the backing
blocks (with the cuts) again as solids in the 3D model and fails if the two disagree.

| item | litres | how |
|---|---|---|
| inside the walls | 52.122 | 222 x 319 x 736 |
| two cross braces | -1.615 | each 222 x 319 x 19 less its four windows 63.5 x 112 with R6 corners: (70 818 - 4 x 7 081) mm² x 19 = 0.807 L |
| corner blocks under the feet | -0.547 | 4 stacks of 2 x 60 x 60 x 19 |
| corner cuts and backing blocks | -0.122 | 2 stacks of 2 x 40 x 40 x 19; the cuts take the inside's corner only where the blocks fill it |
| crossover parts | -0.258 | each stocked part's own size (`analysis/parts_bom.json`; the 50 W resistor in the next row but one) |
| crossover board | -0.241 | the printed board, 210 x 250, with its rim and six feet (two of them 50 long, on the floor) |
| hot resistor on its plate | -0.087 | plate 140 x 135 x 3, plus the resistor |
| inner cable guide | -0.015 | its outline |
| wires, binding posts' studs, screws | -0.040 | estimate |
| woofer | -0.572 | its motor, basket arms, cone and rim take 1.018 L (SB's 3D model), and its Ø205 cut-out behind the flange, 13.5 deep, gives back 0.446 L of air |
| two radiators | +0.826 | each cut-out (Ø187 inside the flush frame, Ø190 behind it) holds 0.533 L, and the radiator's parts inside take 0.12 L |
| felt lining, sealant | 0 | not counted: the felt's fibre takes 0.1-1 L (2-20 % of its volume, by type) but makes the air behave slightly larger, and the sealant fillets take about 0.1-0.2 L; together at most about 0.2 Hz of tuning |
| **net** | **49.452** | |

That is 0.54 L under the 50 L target: the SB23MFCL45-4 has a bigger motor and sits deeper, flush in the baffle. The box
keeps its 774 mm. It hardly matters: a box 1 L smaller tunes about 0.15 Hz higher, so
this moves the tuning by less than 0.1 Hz. The added mass on the radiators sets the tuning (section 13).

## 2. Materials (one box; double everything for the pair)

### Wood and glue

| item | quantity | note |
|---|---|---|
| MDF 19 mm | half of one 2440 x 1220 sheet | the pair's walls, braces, 16 corner blocks and 8 backing blocks all come from one sheet (drawing B08) |
| MDF 22 mm | one piece 260 x 736 | the baffle; one 1220 x 610 piece makes both baffles |
| wood glue, PVA, D3 | about 250 ml | every glued joint except the right side's, the corner and backing blocks |
| epoxy, slow-setting (30 to 60 minutes' working time) | about 100 ml | the right side's final glue-up only (10.6). PVA's 5 to 10 minutes is too short for a panel that slides in onto four edges and three other faces at once |
| packing tape, clear polypropylene | one roll | the release film on the right side's glue faces, from the glue-up until just before the final glue-up; and the side's four seams, taped outside while measuring |
| sealant, acrylic or polyurethane | one cartridge | a bead along every inside joint the right side does not touch, the posts, the T-nuts, the cable guide |
| epoxy, 5-minute | small pack | under the T-nuts' flanges, on the E-nuts' threads, the feet's pins |
| wood filler, primer, paint | as needed | screw heads and edges |
| edge sealer: PVA glue thinned 1:1 with water, or a sanding sealer | as needed | the cut edges and the corner cuts' faces, before the primer (10.6) |

### Screws and fittings

| item | quantity | where |
|---|---|---|
| chipboard screw 4.0 x 50, countersunk | 33 | panel joints (25) and braces (8); positions in B00 and on each sheet. The other 22 joint screws are the right side's (next row) |
| countersunk socket screw M4 x 30 (ISO 10642), for a 2.5 mm hex key | 22 | the right side's: through the baffle (6), the back (6), the top (3) and the bottom (3) into M4 inserts in its edges, and through it into M4 inserts in the braces' right ends (4). Through a 19 mm panel each reaches through all 10 mm of its insert, its tip 11 into the edge; through the 22 mm baffle, 8 into it. They go in dry for the glue-up and come out again; from the feet and the head on, 16 of them hold it (10.4) and go back into their inserts at the final glue-up, and the top's 3 and the bottom's 3 stay out |
| threaded insert for wood, M3 x 8, 304 stainless, hex drive (ALL-NUT B063) | 6 (12 for the pair) | the board's six feet: four in the corner blocks' tops, two in the floor (5.5) |
| threaded insert for wood, M4 x 10, the same | about 38 (about 76 for the pair) | the right side's 22 (section 6), Rw's plate 4 and the cable-tie mounts about 12 (10.1); buy a few more of each size for the off-cut test (section 5). The owner's listing, <https://de.aliexpress.com/item/1005007131126638.html>, gives no hole size (section 5). The owner's first listing, zinc inserts with a flange from M4 up (<https://de.aliexpress.com/item/32867372203.html>), will do for the M4 ones where a flange may stand on the face (Rw's plate, the tie mounts); in the right side's edges and the braces' ends a flange would hold the joint open |
| hex key or hex bit to suit the inserts' drive | 1 for each size | to turn the inserts in straight and flush; the listing gives no key size, so check the inserts you get. Check too how much of each insert is threaded: the hex socket takes the top few millimetres of its bore, where there is no thread. The screw lengths here are from each screw's reach into the insert; choose them for the threaded part of yours (section 5) |
| T-nut M4, four prongs, barrel 8 long, flange Ø16 | 24 | woofer 8, radiators 2 x 8, pressed into Ø5.6 holes from inside (McMaster gives 5.6 for M4; check yours in the off-cut) |
| socket-head screw M4 x 20 (DIN 912) | 24 | woofer: through its flange (8.5) and the foam tape into the 12 mm of baffle behind the recess, the screw takes 4.5 mm of the T-nut's 8 mm barrel with the tape uncompressed and about 6 with it squeezed, at least the screw's own diameter either way. The other 16 hold the radiators: flange 6.5, the tape and the 11 mm of side behind the recess, so they fill the whole barrel and stand up to 1 mm out inside |
| closed-cell foam tape 3 x 10 | about 2.2 m | gasket under the woofer's and radiators' flanges |
| bean gel pads, 95 x 24 x 2 (the owner's; source in the design, `docs/superpowers/specs/2026-12-25-printed-feet-design.md`, section 9) | 8 | two under each foot; measure one bean of the batch first (section 12) |
| socket-head screw M8 x 30, low head (DIN 7984, head 5 high) | 2 | the back feet: a normal head, 8 high, would stand out under them |
| socket-head screw M8 x 50 (ISO 4762) | 2 | the front feet |
| washer M8, large (DIN 9021, Ø24 x 2) | 4 | under each bolt head, to spread the load on the plastic |
| dowel pin Ø6 x 16, hardened steel (ISO 8734) | 4 | one in each foot, against turning |
| threadlocker, medium strength | 1 small bottle | on the feet's bolts |
| zinc alloy E-nut M8, 20 long | 4 | in the bottom, from outside |
| M6 threaded insert for wood (E-nut), 13-15 long | 4 | in the top, for the head's studs (head/README), in Ø8.5 x 15 holes |
| binding posts, Ø4.5 stud | 1 pair | the owner's posts |
| grommet M3 x 6.6 (OD 6, groove 1.6 at Ø3.8) | 6 | the board's feet |
| pan-head machine screw M3 x 14 (ISO 7045, cross recess PH1) + M3 washer (ISO 7089, 0.5 thick, Ø7) | 6 each | through the grommets into the M3 inserts: past the washer (0.5) and the grommet (6.6), it reaches 6.9 mm into the 8 mm insert, its tip inside it |
| PH1 bit with a 1/4-inch hex shank, on a 75 mm extension whose shank passes 8 mm (a one-piece 75 mm PH1 power bit does), in a stubby ratchet | 1 | the floor feet's screws sit 54 mm down their 8 mm tubes, under the board's parts (10.1) |
| aluminium plate 140 x 135 x 3 | 1 | carries Rw: four Ø4.5 holes 10 in from its edges (120 x 115 apart, as the inserts), and two M3 holes marked through Rw's own mounting holes, centred. Drill it only after checking it against the refit's Rw (10.1) |
| spacer 10 long, bore at least 4.2 | 4 | under the plate |
| pan-head machine screw M4 x 20 (ISO 7045, PH2) | 4 | plate to the baffle: through the plate (3) and a spacer (10), 7 mm into a 10 mm M4 insert |
| screw M3 x 10 + nut, thermal paste | 2 | Rw onto the plate |
| added mass for each radiator, M6 | 35 g each | the radiator's rear M6 thread: a bolt and washers weighed to 35 g |
| wire 1.5 mm² (about 15 AWG), red and black | about 3.5 m each | cut to each run as `box/board_wiring.py` models it, plus 0.1 m, rounded up to 0.05 m: the post pair 0.15 m each, the woofer pair (red 0.95 m, black 1.20 m), the Rw pair 0.20 m each. For the measuring: a temporary pair from the posts to the woofer's cut-out, about 1.1 m each, and two short leads on the woofer's terminals, about 0.3 m |
| lever connectors (WAGO 221 or similar) | 2 | the temporary pair to the driver being measured (`docs/measuring.md`) |
| push-on (spade) connectors, insulated, for 1.5 mm² wire | 4 | onto the woofer's two tags: the board's woofer pair (10.1) and the two short leads for the measuring (10.2). SB's data sheet gives no tag size: to fit the woofer's tags, check their width |
| cable ties 2.5 wide | about 40 | through the board's slots, two for each coil and capacitor (18); through the mounts (about 12), with the woofer's two loops (10.1); and spare |
| screw-in cable-tie mounts, with a hole for M4 | about 12 | to tie the woofer's pair and the coax's cords down inside (10.1). Each sits on an M4 insert in bare MDF: the felt is cut away under it (section 7) |
| pan-head machine screw M4 (ISO 7045, PH2), as long as the mount's base is thick plus 7 to 10 mm | about 12 | one through each tie mount, reaching through most of its 10 mm insert, the tip inside it (a mount whose base is 3 thick: M4 x 10 or M4 x 12) |
| felt 10 mm | about 0.6 m² | wall lining (section 9) |

### Printed parts (PETG)

| file | quantity | what |
|---|---|---|
| `box/print/XB_GrommetTest.stl` | 1 | print first: tabs with 3.6 / 3.8 / 4.0 holes; snap a grommet into each and keep the size that holds without tearing (the board uses 3.8) |
| `box/print/XB_BoardX.stl` | 1 | the board, 210 x 250, face down, no supports, 302 g. Print it after the refit, as rebuilt for the refit's parts (10.1) |
| `box/print/BX_FootFrontLeft.stl`, `BX_FootFrontRight.stl`, `BX_FootBackLeft.stl`, `BX_FootBackRight.stl` | 1 each | the feet (section 12), lettered FL, FR, BL, BR on their top faces: back 14.80 mm, front 35.50 mm tall; 213 g (front) and 93 g (back) printed solid |
| `box/print/BX_BraceTemplate.stl` | 1 | the braces' router guide (section 5.6): a 10 mm plate with a lip 6 deep and 4 wide, 0.5 clear of the brace, 231 x 328 overall; lip up, no supports, 636 g |
| `head/print/CH_CableGuide.stl` | 2 | one glued on each face of the top, around the cable hole |
| `head/print/CH_DrillGuide.stl` | 1 | guides the drill for the head's studs |
| `box/print/BX_WooferGuard.stl` (1), `BX_RadiatorGuard.stl` (2), `BX_Socket.stl` (11), `BX_WooferTemplate.stl`, `BX_RadiatorTemplate.stl` | as listed | the driver guards, their sockets and drilling templates (design: docs/superpowers/specs/2026-12-19-driver-guards-design.md) |

### Crossover parts (one box)

**Don't buy these yet.** They are fitted to the manufacturers' published curves. Measure the finished box and head
first (section 8 and `docs/measuring.md`), refit the crossover to those measurements, and buy what the refit names:
some values will move.

From `analysis/parts_bom.json`: one stocked part per position (12 parts), all from quint-store's crossover range
except the 50 W resistor, which quint-store doesn't stock (its largest is 20 W). The values were rounded to stocked
parts and the response checked again with them (chart `analysis/charts/19_stocked_parts.png`). Prices are
quint-store's on 2026-12-24, VAT included; the resistor's is RS Ireland's, as a guide.

| part | value | item | where | price |
|---|---|---|---|---|
| L1 | 5.6 mH | Jantzen H-core coil 1.4 mm, 000-5176 (0.26 Ω) | board | € 32.70 |
| Rw | 1.5 Ω 50 W | Arcol HS50 (RS) | aluminium plate | € 4.61 |
| C1 | 330 µF | Jantzen ECap 100 V, 001-0092 | board | € 10.84 |
| Rm | 6.2 Ω | Jantzen ceramic 20 W | board | € 1.99 |
| C2 | 39 µF | Jantzen ECap 100 V, 001-0059 | board | € 2.82 |
| L2 | 10 mH | Jantzen air-core 0.7 mm, 000-1248 (3.7 Ω) | board | € 22.88 |
| L3 | 1.5 mH | Jantzen air-core 0.5 mm, 000-1866 (1.98 Ω) | board | € 7.76 |
| C3 | 3.3 µF | Jantzen Cross Cap 400 V, 001-0242 | board | € 2.30 |
| Rt | 7.5 Ω | Jantzen ceramic 20 W | board | € 1.99 |
| C4 | 1.8 µF | Jantzen Cross Cap 400 V, 001-0237 | board | € 1.77 |
| L4 | 0.12 mH | Jantzen air-core 1.0 mm, 000-1682 (0.14 Ω) | board | € 4.84 |
| C5 | 12 µF | Jantzen Cross Cap 400 V, 001-0266 | board | € 9.16 |
| | | | **one speaker** | **€ 103.66** |

The pair costs € 207.32 in parts, before shipping, wire and the resistor's plate. (These are the values fitted on
2026-12-27 to the SB23MFCL45-4, mounted flush, with one series resistor, Rw, in place of the three-part compensation
network; the crossover for the ceramic woofer before it cost € 343.82 the pair.)

The speaker's impedance falls to 3.3 Ω near 72 Hz. Use an amplifier rated into 2 Ω.

**The speaker is rated 120 W into 4 Ω** of pink noise (20 Hz to 20 kHz, 6 dB crest factor, as SICA rates the coax;
the owner's choice): the crossover shares that power out, and the parts allow up to 440 W (the tweeter's resistor Rt
comes first, at 448 W), so at 120 W every crossover part stays inside its rating (`docs/sound-design.md`, section 4,
Power rating). **For test tones and sweeps the ceiling is 15.5 V rms at the amplifier, a 60 W sine into 4 Ω:** a steady
sine puts all its power into one frequency. The owner's amplifier, an Audiophonics LPA-S400ET with two Purifi 1ET400A
modules, is rated 425 W into 4 Ω and 450 W into 2 Ω: it gives up to 41.2 V rms as a sine. A signal of 6 dB crest factor
it clips at 29.15 V rms, 212.5 W, well over the speaker's rating. The volume matters for steady tones: at the
amplifier's lowest gain setting (20 dB) a 2 V source at full scale gives about 20 V as a steady tone (100 W into 4 Ω),
so for test tones the volume's top end sits about 2 dB over the ceiling; keep them below the top. Music, whose average
is far below its peaks, stays well under.

**The resistors and test tones.** Up to 15.5 V every crossover part stays inside its rating, even with a steady sine at
any frequency: 8.3 W in Rm (near 590 Hz) and 13.4 W in Rt (near 13 kHz), of their 20 W; 30.2 W in Rw (near 73 Hz), of
its 50 W. Pink noise at the speaker's 120 W rating puts 4.9 W into Rm, 5.4 W into Rt and 11.1 W into Rw; 10 W of pink
noise puts 0.41, 0.45 and 0.92 W into them. Above the ceiling, a sine passes Rt's rating from 90 W and Rw's from
99.5 W. **At the amplifier's full 41.2 V a steady bass tone near 119 Hz would put 141 W into the 50 W Rw**, and only the
volume control prevents that. So keep every test tone and sweep under 15.5 V on the binding posts (the multimeter, AC
volts, tells). The coax's own rating covers both its sections: SICA rates the whole coax 120 W, cone and tweeter
together, and gives no split; the model estimates the tweeter's share at 14.6 V rms on its terminals and the cone's at
23.7 V, neither reached within the test-tone ceiling nor at the speaker's rating (`docs/sound-design.md`, section 4).

## 3. Tools

- A table saw or track saw: square, repeatable cuts are what make the box airtight.
- A router with a circle jig and a 6-8 mm spiral bit for the round cut-outs, and a top-bearing pattern bit, 12.7 mm
  (1/2") or 12 mm, with a cutting length of at least 25, for the brace windows through `BX_BraceTemplate`
  (section 5.6). A jigsaw for the windows' rough cut, double-sided tape and two small clamps to hold the guide.
- A drill with a depth stop, bits Ø3, 4.5, 5.6, 6.5, 8, 8.5, 9, 10, 11, 12 and 16, and a countersink; for the threaded
  inserts Ø4.6, 4.7 and 4.8 and Ø6.0, 6.1 and 6.2, so that the off-cut test (section 5) can settle each hole; a
  long-series Ø2 bit (DIN 340, about 85 long) to check the board's feet over their inserts (10.1). The tie mounts'
  inserts are drilled through the open side, those under the top and on the upper brace in the 284.5 between them: if
  your drill with a Ø6.1 bit in it is longer than that, a right-angle drill attachment (10.1, step 5). For the right
  side's 22 pilots (section 6), a self-centring (Vix) bit with a Ø3 drill that reaches 35 deep, or a centring sleeve
  that fits the Ø4.5 holes with a Ø3 bore. An 8 mm hardwood dowel, in case a board-foot insert has to be moved (10.1,
  step 5).
- A drill-driver with an adjustable clutch, for the 33 chipboard screws, and a screwdriver to suit them; a 2.5 mm hex
  key for the right side's 22 M4 screws, which go in by hand, and a 2.5 mm hex bit for the drill-driver for glue-up step
  1 (section 7), where the glue's open time is short; a PH2 screwdriver for the M4 pan heads of Rw's plate and the tie
  mounts; and the inserts' hex key (section 2).
- Crimping pliers for insulated push-on connectors: one goes on the end of each of the woofer's wires (10.1, step 10)
  and its short leads for the measuring (10.2, step 1).
- A fine pull saw (a Japanese ryoba or dozuki) and a straight, flat board about 300 long with 120-grit paper glued on,
  for the corner cuts (section 7).
- A digital angle gauge (or a phone's level) for the tilt.
- A caliper, for the inserts' core (section 5) and the feet's pads (section 12).
- A torque screwdriver that reaches 1.5 Nm, with a 6 mm hex bit, for the feet's bolts.
- Clamps: at least six that open to 800 mm. A large square.
- A soldering iron of 60 W or more (for the coils' 1.4 mm wire), solder, heat-shrink, a multimeter.
- For the tightness check before measuring and the tuning check (sections 8 and 13): a measurement interface with
  REW, a DATS, or a similar impedance meter.
- A dust mask, FFP2 at least and better FFP3, and a vacuum or dust extractor on the saw, the router and the sander. MDF
  dust is very fine; the hand-sanded corner cuts make the most of it.
- A helper for the first glue-up (section 7, step 1) and for the final one (10.6).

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
| baffle | 1 | 260 x 736 | 22 |
| back | 1 | 260 x 736 | 19 |
| side (left, right) | 2 | 319 x 736 | 19 |
| brace | 2 | 222 x 319 | 19 |
| corner block | 8 | 60 x 60 | 19 |
| backing block | 4 | 40 x 40 | 19 |

Drawing B08 lays the pair's 19 mm parts on one 2440 x 1220 sheet:

1. Rip strip 1 at 736 wide, along the sheet's 2440 length. Cross-cut it into four sides of 319 and two backs of 260.
2. Rip strip 2 at 360 wide. Cross-cut it into four caps (tops and bottoms) of 260 and four braces of 222. Then rip the
   braces to 319, on the same fence setting as the sides' width.
3. The off-cut is about 117 mm wide. Rip one 60 mm strip from it and cross-cut the 16 corner blocks (60 x 60, about
   1010 mm of the strip). Rip one 40 mm strip and cross-cut the 8 backing blocks (40 x 40, about 350 mm of it). Keep
   the rest for test pieces: try the router jig, the woofer's recess, a T-nut, a guard socket, an E-nut and the threaded inserts (section 5)
   in it before touching the real panels, and practise the corner cut on a corner glued up from three scraps.

Cut all parts that share a size on one stop, so that they match each other exactly. If the sides differ by half a
millimetre, the box will not close airtight. Cut the right side exactly like the left one, not undersize: it goes on
and off on its tape, and an undersize side would leak while you measure (section 14).

Mark each part on its inner face with its name and an arrow pointing to the front. Each panel has an inner and an
outer face, and the holes are listed per face.

## 5. Machining each panel

All positions are the hole's centre, measured from two edges of that panel, as in
[`B00_tables.md`](../box/drawings/B00_tables.md). On the baffle, back and sides every "v" is measured from the panel's
own bottom edge; these panels stand on the bottom panel, so their bottom edge is the inner floor, 19 above the box's
bottom face. On the top and bottom, "v" is measured from the front edge.

**Threaded inserts: test one first.** Wherever a screw would go straight into the MDF, it goes into a threaded insert
(section 14): M3 x 8 under the board's six feet, M4 x 10 for the right side's 22 screws, Rw's plate and the tie mounts.
The hole is the insert's core diameter (its body inside the outer thread: measure yours with a caliper), tried in an
off-cut first. The seller gives no hole size. Accu-Components' chart for comparable inserts gives 4.6 to 4.8 for M3 and
6.0 to 6.2 for M4, so start at Ø4.7 and Ø6.1 (the drawings give these as starting sizes), and in the off-cut try an M4
in an edge as well as in the face. Turned in with its hex key, the insert must go in straight without forcing and then
hold without turning: if it forces or splits the off-cut, drill the next size up; if it turns, the next size down. **MDF
edges split under an insert.** The right side's 18 go into its edges and the braces' 4 into their ends, so drill those
exactly as your test in an off-cut edge settled, and set a test insert in an off-cut edge before the first real one. Set
every insert straight, with its hex key, until its top is flush with the face, not past flush. Each hole is the insert's
length plus 2 deep, for the drill's point, and deeper where a screw's tip passes the insert: 10 for an M3, 12 for an M4,
13 for the right side's. **Check the threaded length.** The guide gives each screw's reach into its insert, from the top
of the insert down: 6.9 of the M3's 8 under the board's feet, 7 of the M4's 10 under Rw's plate, all 10 for the right
side's screws through a 19 mm panel and 8 through the baffle, 7 to 10 for the tie mounts'. A hex-drive insert's socket
takes the top few millimetres of its bore, where there is no thread, so only the reach below the socket holds. Before
you buy the screws, measure on a test insert how deep its socket goes, down to where the thread starts, with the
caliper's depth rod. Each screw should hold on at least a standard nut's height of thread, 2.4 for M3 and 3.2 for M4
(ISO 4032), and these lengths do with a socket up to 3.8 deep. With a deeper socket, choose any screw that falls short
longer by the difference; if its tip then passes the insert, drill its hole deeper by as much, so that the tip still
stops 2 mm before the end.

The 22 holes for the right side's screws (the baffle's 6 on the right, the back's 6 on its left seen from behind, the
top's 3 and the bottom's 3 into the right side, and the right side's own 4 into the braces) are countersunk for the
M4 x 30's head, Ø9 (ISO 10642); the others for the chipboard screws' Ø8.

### 5.1 Baffle (22 mm), drawings B04 and B04b

1. **Woofer recess first: Ø235, 10 deep,** centre 130 from the left edge and 618 from the bottom edge. The woofer's frame
   (Ø234.25, 8.5 thick) lies in it flush with the baffle's face, on foam tape squeezed to about 1.5 mm. Rout it with the
   circle jig before the cut-out, while the centre still holds the jig's pin, in two or three passes.
   - **Its top comes 0.5 mm from the panel's top edge.** Clamp a straight scrap of the same 22 mm MDF tight against that
     edge, level with the face, so that the bit does not break the thin strip out. Then wick thin superglue into the
     strip. The top panel is glued against it later.
   - Try the depth in an off-cut first, with the woofer's own flange and a piece of the tape: the frame should sit
     level with the face when the tape is squeezed. Rout deeper if it stands proud; keep at least 10 mm behind it.
   Then the **cut-out Ø205** round the same centre, through, in three or four passes, the panel screwed to a sacrificial
   board. A 15 mm wide ledge, 12 mm thick, is left for the frame.
2. **Eight Ø5.6 holes for the woofer's T-nuts**, through the ledge, on a Ø219 circle round the same centre. The first is 22.5°
   clockwise from straight up, the rest every 45°, so no hole sits on the level line and none on a guard socket.
   Positions (u from the left edge, v from the bottom edge): (171.9, 719.2), (231.2, 659.9), (231.2, 576.1),
   (171.9, 516.8), (88.1, 516.8), (28.8, 576.1), (28.8, 659.9), (88.1, 719.2). Check them against the woofer itself.
   It has its two terminals on opposite sides of its basket, each in line with a bolt hole: lay it on the cut-out with
   its red (+) terminal in line with the hole at (88.1, 516.8), 22.5° left of straight down seen from the front. Its
   - terminal is then in line with the hole at (171.9, 719.2), 22.5° right of straight up.
3. **Press the T-nuts in from the inner face.** Turn each so that no prong points at the cut-out: the flanges reach
   to 1 mm inside its edge, and the prongs land on a 4 mm web. Put a drop of epoxy under each flange, then pull it home
   with an M4 screw and a large washer from the front. Leave the guard sockets for later (section 11).
4. **Twelve screw holes** for the joints into the sides: Ø4.5 through, countersunk on the front, 9.5 from each side edge,
   at 40, 162.6, 285.2, 407.8, 530.4 and 653 from the bottom edge. The top pair stops 31.5 short of where the corner
   cut will cross the screw line (684.5), so the saw meets no screw, and its heads stay 3.5 clear of the recess. The six on the
   right take the right side's M4 x 30, into inserts in its front edge (section 6), dry until the final glue-up.
5. **Inner face (B04b): nothing yet.** Rw's plate stands on four 10 mm spacers on four M4 inserts, which are set at the
   refit, marked through the plate, while the right side is off (10.1): the refit may change Rw.

### 5.2 Sides (two, both the same), drawing B06

The holes are symmetric front to back, so the left side is the same panel mirrored. The two sides are identical:
nothing is mounted on the right side's inner face any more (Rw's plate moved to the baffle). Positions are (u from the
side's own front edge, v from its bottom edge).

1. **Radiator recess first: Ø219, 8 deep,** in the outer face, then the **radiator cut-out Ø190** through its floor,
   centre 159.5 from the side's own front edge and 321.5 from its bottom edge. The recess takes the frame (6.5) on its
   squeezed foam tape, so that the radiator lies flush; 11 mm of MDF stay behind it. Rout it before the cut-out: the
   circle jig needs the centre. On the two sides the recess is on opposite faces: mark each side's outer face first.
2. **Eight Ø5.6 holes for the radiator's T-nuts**, through, on a Ø207 circle, turned 22.5° as on the baffle:
   (199.1, 417.1), (255.1, 361.1), (255.1, 281.9), (199.1, 225.9), (119.9, 225.9), (63.9, 281.9), (63.9, 361.1),
   (119.9, 417.1). Press the T-nuts in from the inner face as on the baffle: prongs turned away from the cut-out, a
   drop of epoxy under each flange. The holes go right through, so the epoxy is what keeps them airtight.
3. **Four screw holes for the braces**: Ø4.5 through, countersunk on the outer face, at (40, 201), (279, 201),
   (40, 442) and (279, 442). These land on the braces' mid-thickness. On the right side they take M4 x 30 into inserts
   in the braces' right ends (section 6).

The sides take no other screws: the baffle, back, top and bottom screw into their edges, into pilots in the left
side's and into 18 M4 inserts in the right side's (section 6). Mark the right one "RIGHT, DRY" on its inner face.

### 5.3 Back, drawing B05

1. **Binding posts: two Ø4.5 holes**, through, 81 from the bottom edge (100 above the box's bottom face), 117.5 and
   142.5 from the left edge seen from behind (25 apart, centred). The red (+) post goes in the right-hand hole seen from
   behind.
2. **Sixteen screw holes**, Ø4.5, countersunk on the outer face. Twelve go into the sides, 9.5 from each side edge,
   at 40, 171.2, 302.4, 433.6, 564.8 and 696 from the bottom edge (not the baffle's heights: the corner cuts do not
   reach the back, so its rows run the full height); the six on the left seen from behind take the right side's
   M4 x 30, into inserts in its back edge. Four go into the braces, at (59, 201), (201, 201), (59, 442) and
   (201, 442) seen from behind.

The back's inner face takes nothing: the board lies on the floor.

### 5.4 Top, drawing B02

1. **Cable hole Ø12**, through, 130 from the left edge and 281.5 from the front edge.
2. **Nine screw holes**, Ø4.5, countersunk on the outer face, none of them into the baffle: above the woofer its top edge
   is only 16 to 18 mm deep over the cut-out, and a 50 mm screw would come out in it. Glue and clamps hold that joint
   (section 7, step 9).
   - into the back: 9.5 from the back edge, at 40, 130 and 220 from the left edge;
   - into the sides: 9.5 from each side edge, at 110.5, 205.8 and 301 from the front edge (the three on the right take
     the right side's M4 x 30, into inserts in its top edge).

   Each screw stays 40 from where the corner cut crosses its line.
3. The head's four M6 E-nuts are drilled later, through `CH_DrillGuide`, on the finished box (section 11).

### 5.5 Bottom and corner blocks, drawings B03 and B03b

1. **Ten screw holes**, countersunk on the outer (under) face: into the baffle 11 from the front edge and into the
   back 9.5 from the back edge, each at 74 and 186 from the left edge; into the sides 9.5 from each side edge, at
   71.5, 180 and 288.5 from the front edge, both sides alike: the right side's M4 x 30 have the wider head (Ø9,
   against the chipboard screws' Ø8), and the left row keeps their places. Every one keeps at least 5 mm clear of the
   feet's tops.
2. **Corner blocks.** Glue two 60 x 60 squares on top of each other, then glue each stack on the bottom's inner face
   in the corner that the walls will make, 1 mm in from the walls' lines so that no block can stop a wall seating:
   20 to 80 from a side edge, 23 to 83 from the front edge at the front, and 20 to 80 from the back edge at the back.
   The blocks go inside the box; only the feet are outside. Clamp for an hour.
3. **Feet, drilled from outside once the glue has set**, at 32 and 228 from the left edge and at 32 and 328 from the
   front edge, each over its block: the bolts sit 32 in from every face.
   - Ø9, 32 deep: through the bottom and 13 into the block, so that the bolt's tip goes in past the E-nut (the drill's
     point takes the last 2.7 mm). The bore ends 25 under the block's top.
   - Ø11, 20 deep: the E-nut's bore. The E-nut is 20 long against the bottom's 19, so its last millimetre sits in the
     block. Accu-Components and McMaster both give Ø11 for an M8 x 20 zinc insert; try one in the off-cut first.
   - Ø6.5, 11 deep: the turn-stop pin's hole, 20 from each E-nut towards the box's middle: at 32 and 228 from the left
     edge and at 52 (front feet) and 308 (back feet) from the front edge. The depth is to the drill's tip, so that the
     pin's 8 mm go in at full width, clear of the drill's point. The hole stays in the bottom panel, over its block,
     with 8 mm of the panel's 19 left above it.
   - Chamfer the edges of the Ø11 and Ø6.5 holes lightly with the countersink: raised MDF fibres round a hole would hold
     the foot off the box.
   - Screw the E-nut in flush with a hex key, a little epoxy on its thread.
4. **Inner face (B03b): the board's six inserts, now, on the bench.** The board's six feet are screwed into M3 x 8
   inserts at 35 and 225 from the left edge and at 68, 183 and 298 from the front edge: the four at 68 and 298 in the
   corner blocks' tops, the two at 183 in the floor. All six sit 16 from a side wall's inner face. Once the blocks' glue
   has set, mark the six exactly (measure each twice: the printed board's feet must land on them), drill each Ø4.7 x 10
   (or the size your off-cut test settled, section 5), square to the face, and turn an insert in with its hex key until
   it is flush. Put a square of masking tape over each until the board goes in, so that no glue, sealant or dust gets
   into its thread. In 10.1 the board's feet go straight onto them.

### 5.6 Braces (two), drawing B07

1. **The cross.** Four windows 63.5 x 112 in each 222 x 319 brace, corners R6, leaving rails 35 wide all round and two
   bars 25 wide on the centre lines: one front to back in the middle, one side to side 159.5 from the front edge, level
   with the radiators' centres. Cut them through the printed guide, `BX_BraceTemplate`, which has the four windows at
   their exact size and place:
   1. Lay the guide on the brace with its lip over the brace's edges, its word BACK at the brace's back edge, and trace
      the four windows with a sharp pencil.
   2. Take the guide off and cut each window with the jigsaw 2 to 3 mm inside the lines (drill a start hole in each).
   3. Put the guide back with its lip over the brace's edges, and fix it with double-sided tape and two clamps on its
      ends.
   4. Rout once round each window with the top-bearing pattern bit, the bearing running on the guide, clockwise round
      the inside of each window seen from above.

   A 12.7 mm bit leaves corners of R6.35 instead of R6, which is harmless. The windows are symmetric front to back, so
   only the wire hole makes a brace one way round.
2. **Wire hole Ø16** through the back rail, on the middle: 111 from either side edge and 17.5 from the back edge, at
   the guide's Ø3 mark (BACK is cut beside it). Drill a Ø3 pilot through the mark with the guide still on, then the
   Ø16 with a scrap under the brace so that it does not split out. The woofer's pair and the coax's two cords come down
   the back wall through it to the board; for the measuring, the temporary pair goes up through it.

### 5.7 Backing blocks (two stacks), drawings B02, B04 and B06

Glue two 40 x 40 squares face to face, edges flush, and clamp; make two stacks, each 40 x 40 x 38. They fill the
top compartment's two front corners, behind the corner cuts: without them the cut would open the box, because its
plane passes 11.5 inside the box's inner corner. They go in during the glue-up (section 7, step 8).

## 6. Dry fit

Clamp the bottom, the back, both sides, both braces and the baffle together without glue, with the top clamped on.
Stand each brace on the same spacers as in the glue-up (section 7, steps 3 and 5): 191.5 tall on the floor for the
lower one, 222 tall on the lower brace for the upper one. Check that:

- the diagonals of the front and of each side are equal (within 1 mm);
- the braces slide in without forcing and touch all four walls;
- the woofer drops into its recess, level with the baffle's face, with its holes on the T-nuts, and each radiator sits
  in its own, level with the side's face;
- each backing block stands in its top front corner against the baffle and the side, its top face level with their
  top edges, and clears the woofer's cut-out (by 4.5).

Then, with the box still clamped and square, drill every screw pilot now, not during the glue-up: Ø3 and 35 deep,
through each countersunk hole into the edge behind it, the drill square to the panel. That is all 55: the back into the
sides 12, the bottom 10, the baffle into the sides 12, the top 9 and the braces 12. The right side's 22 (next
paragraph) are drilled with the self-centring (Vix) bit or through the centring sleeve (section 3), so that each pilot
starts on the Ø4.5 hole's centre: a bare Ø3 bit in a Ø4.5 hole can wander 0.75 mm, and a machine screw into an insert
forgives far less than a chipboard screw into a pilot. Lay the clamped box on its side to reach the bottom's holes. Draw
a pencil line across every joint on the outside, so that each panel goes back where it was, and take the box apart. The
glue-up then only has to glue, place and screw, and the screws in their pilots pull each panel back to where it was
drilled.

Of those pilots, 22 are the right side's: the baffle's 6, the back's 6, the bottom's 3, the top's 3 and the braces' 4.
They and the witness lines across the right side's joints put it back in the same place every time it goes on: for
the glue-up, for the measuring, for the electrical check and at the final glue-up. Draw those lines boldly. Once the
feet and the head are on, only 16 of them can be reached: the top's 3 and the bottom's 3 stay out from then on (10.4).

**The right side's 22 inserts.** The right side comes off and goes back on several times, so its screws go into threaded
inserts, not into the MDF. With the box apart, open those 22 pilots to the inserts' hole: the 18 in the right side's own
edges (the baffle's 6 in its front edge, the back's 6 in its back edge, the top's 3 and the bottom's 3 in its top and
bottom edges) and the 4 in the braces' right ends. Ø6.1 x 13 to start (section 5), the bit following the pilot, square
to the edge. Turn an M4 x 10 insert into each with its hex key, straight, until its top is flush with the edge, not past
flush: one left standing proud holds the joint open. **MDF edges split under an insert:** drill these exactly as your
test in an off-cut edge settled, and set a test insert in an off-cut edge before the first real one. From now on the
right side goes on with 22 M4 x 30 countersunk socket screws (section 2), turned by hand with the 2.5 mm hex key into
these inserts: through a 19 mm panel each reaches through all 10 mm of its insert, through the 22 mm baffle 8 into it,
and its tip stops at least 2 mm before the hole's end. If a screw will not start, do not force it: turn it out, check
that the witness lines meet and that its insert is flush and clean, then start all of that side's screws by a turn or
two before tightening any. The braces' left ends and every other edge keep their pilots for the chipboard screws.

## 7. Glue-up (in this order)

Wipe off squeezed-out glue inside with a damp cloth before it sets: dried glue beads take up air and can buzz. Keep
felt and sealant off the glue lands, the strips where a brace, the baffle or the top will be glued.

**The tie mounts' places.** The wires from the board are tied to the walls through screw-in mounts (10.1, steps 5 and
10), each screwed into an M4 insert set in bare MDF: on 10 mm of felt a mount would not sit firm. So before felt goes on
the back (steps 4 and 6) and on the top's inner face (step 9), mark each mount's place on the MDF and cut a square the
size of a mount's base out of the felt there, so that the mount sits on bare MDF: on the back up its middle, straight
above the braces' wire holes, from the lower brace to the top, every 100 to 150; under the top on the black wire's line,
34 right of the middle seen from the front, from the back forward every 100 to 150 to the last one, 45 behind the
baffle. The braces and the baffle stay bare.

Mind the glue's open time: PVA stays workable for about 5 to 10 minutes after it goes on (your glue's label gives its
own). With the pilots drilled (section 6), each step is glue, place, screw and check within that time. Rehearse each
step dry first, with the screws in their pilots. Set the drill-driver's clutch low and stop as the head goes just under the
surface: a head driven hard crushes the MDF and the surface swells round it.

Work with the box standing on its bottom: the baffle stands on the bottom's front strip and the top lies on the walls,
so gravity holds both. Lay it on its side only to drive the screws through the bottom, and never on its back, where the
binding posts stick out.

**The right side goes on dry.** Everything else is glued square to it, so it stays screwed on through the whole glue-up,
but none of it is glued to it. Before step 1, cover every face of the right side that could meet glue with one layer of
packing tape, laid flat and trimmed flush, as a release film: its four edges, and on its inner face the strips where the
two braces' ends and the right backing block meet it (the corner blocks stand 1 mm clear of it, section 5.5). Cut the
tape open over each of the 18 inserts in its edges, so that each screw goes into its insert clean. No glue goes on the
right side, and its 22 M4 x 30 go in dry into their inserts (section 6), by hand with the 2.5 mm hex key, or in step 1,
where the glue's open time is short, with a 2.5 mm hex bit in the drill-driver at its lowest clutch setting, stopped as
each head seats, then a last turn by hand. The tape stays on its edges through the measuring, so that the side goes back
snug, and comes off just before the final glue-up (10.6).

The box is closed one compartment at a time, from the bottom up, while its front is still open. Finish everything in
a compartment before the brace above it goes in; what the right side's joints need is done when it comes off
(step 11).

1. **Back and sides on the bottom.** First, before any glue goes on, screw the taped right side to the bottom. Lay the
   side on the bench outer face down and stand the bottom on its right-hand edge against the side's bottom edge, inner
   face to it, so that the bottom's right-hand edge and the side's outer face both rest on the bench, flush. The side is
   shorter than the bottom: its front edge goes 22 behind the bottom's front edge and its back edge 19 in front of the
   bottom's back edge, where the baffle and the back will stand. Only there do the bottom's three holes meet the side's
   inserts: sight each insert through its hole. A clamp or a helper holds the bottom on its edge until the first screw
   bites; turn the three M4 x 30 in by hand. Then stand the pair up, the bottom flat on the bench and the side upright
   on it, and check that the witness lines across this joint (section 6) meet. Then the glue: this step needs two
   people, two glued panels and 17 screws at once, so rehearse it dry. Glue the bottom edges of the back and the left
   side, and the left side's back edge. Stand them on the bottom beside the right side: the back flush with the bottom's
   back edge, the left side flush with its left edge. Screw through the back into the sides (12; the six into the right
   side's inserts dry, M4 x 30, with the hex bit at the lowest clutch). Lay the assembly on its side and screw through
   the bottom into the left side and the back (5 more of its 10; the two at the front go into the baffle later). Stand
   it up and check square. Then screw the top on dry, with no glue and four of its screws, into the sides and the back:
   it holds the walls' top edges square until the baffle is on (step 7).
2. **Bottom compartment, through the open front.**
   - Fit the binding posts, the red one in the right-hand hole seen from behind, and seal round them on the inside. No
     wires yet: the temporary pair goes on for the measuring (10.2), the board's pair after the refit (10.1).
   - Run a bead of sealant along the floor's joints with the back and the left side, up the back's left corner to the
     lower brace's position, and round each corner block. The right side's joints get no sealant: the epoxy seals them
     (10.6).
   - Glue felt (section 9) on the back and the left side from 130 above the inner floor to 5 mm under the lower brace's
     position. Stop it 25 mm short of the front edges, where the baffle is glued, and 5 mm short of the right side's
     inner face. The floor stays bare until step 11: the lower brace's spacers (step 3) stand on it as they did in the
     dry fit, when the brace's pilots were drilled, and on 10 mm of felt they would hold the brace off its pilots.
3. **Lower brace.** Glue its left and back edges (its right end stays dry against the tape; its front edge is glued
   with the baffle) and rest it on two spacers 191.5 tall standing on the floor between the corner blocks: its
   underside is then 210.5 above the box's bottom face and its top face 229.5. Check that the front's diagonals are
   equal, then screw through each side (2; the right side's M4 x 30 dry, into the brace's inserts) and the back (2).
   Take the spacers out through the front, then run sealant along the brace's joints with the left side and the back,
   above and below.
4. **Middle compartment.** Seal the back's left corner between the braces, and glue felt on the back between the
   braces, cut away at the tie mounts' places (above). The sides stay bare here: they carry the radiators.
5. **Upper brace.** The same, on spacers 222 tall standing on the lower brace (top face 470.5 above the bottom face).
   Spacers out, sealant above and below.
6. **Top compartment.** Seal the back's left corner above the upper brace. Glue felt on the back above the upper brace
   (cut away at the tie mounts' places) and on the left side above it, clear of the backing block's place (the top 38
   of the side's front 40) and of the glue lands. The right side's felt goes on it when it comes off (step 11).
7. **Baffle.** Glue the left side's front edge, both braces' front edges and the bottom's front strip; the right side's
   front edge stays dry on its tape. Set the baffle on the bottom, flush with the sides. Screw through the baffle into
   the sides (12; the six into the right side's inserts dry, M4 x 30), and through the bottom into the baffle (2; lay
   the box on its side for these, once the baffle's own screws are in). Unscrew the dry top. Then seal the baffle's
   inside joints in the top compartment, from the open top; those in the middle and bottom compartments are sealed
   through the open side (step 11).
8. **Backing blocks.** Glue a stack into each top front corner: 40 along the baffle and along the side from the
   corner, its top face flush with their top edges (check with a straight-edge laid across them). The left one is glued
   to the baffle and the left side, the right one to the baffle only, its face against the right side sitting on the
   tape; both are glued to the top in the next step. Run sealant along the left block's edges against the baffle and
   the side, and along the right block's edge against the baffle.
9. **Top.** Glue one `CH_CableGuide` to the top's inner face first, its bore over the cable hole and its W and T marks
   as head/README shows. Put sealant on its lip: it also seals the hole. Glue felt on the top's inner face round it,
   clear of the glue lands and the backing blocks, and cut away at the tie mounts' places on the black wire's line.
   Glue the top edges of the left side, the back and the baffle and the blocks' top faces (not the right side's top
   edge), lay the top on, flush all round, and screw through it into the back and the two sides (9 screws). The three into the
   right side are M4 x 30, dry, into its inserts. No screw goes into the baffle: pull the top down onto it with two
   small clamps, from the top to the upper edge of the woofer's cut-out, a scrap under each jaw, until the glue has set.
   Check that the cable guide's bore still lines up with the hole. Seal the top's inside joints with the baffle, the
   back and the left side through the woofer's cut-out.
10. **Corner cuts**, once the glue has set (a day), with the right side still screwed on: its corner is cut together
    with the top, the baffle and the backing block, so that it fits again in one plane. Each cut takes the upper front
    corner off at 45 degrees in every view, 80 along each of the corner's three edges. The plane meets the top, the
    baffle, the side and the backing block, so no table saw can make it in one pass.
    1. **Mark the triangle.** From the corner, mark 80 along the top's front edge, 80 along the top's side edge, and
       80 down the front edge between the baffle and the side. Join the three marks with straight lines, one on each
       face: on the top, on the baffle and on the side.
    2. **Saw just outside the lines** with the pull saw, about 1 mm on the waste side, keeping the blade in the plane of
       all three lines. Start at the corner's tip and watch two lines at once.
    3. **Sand flat to the lines** on the straight board, moving it across the whole face so that it stays one plane;
       check with a straight-edge in several directions. Wear the mask: this makes the most dust of the whole build.

    The cut face leaves at least 10.4 mm of MDF behind it everywhere (at the backing block's lower inner corner),
    so the box stays airtight; the cut passes 15.2 clear of the woofer's frame.
11. **The right side off.** Take out its 22 M4 screws and lift it off: the tape lets it go. Leave the tape on it.
    Then, through the open side:
    - seal the baffle's inside joints in the middle and bottom compartments, and anything else the earlier steps could
      not reach, keeping the sealant off every face the right side will meet;
    - glue the floor's felt (section 9) between the corner blocks, from the baffle to the back and 5 mm short of the
      right side's line, with a Ø30 hole, or a notch to the wall, round each of the board's two floor inserts (35 and
      225 from the left edge, 183 from the front edge: drawing B03b). Centred on its insert, a hole meets the wall: the
      left one would leave a 1 mm sliver of felt against the left side, and the right one runs out through the felt's
      edge, 5 mm short of the right side's line, so cut either as a notch to the wall if that is easier. Cut by hand in
      10 mm felt, a Ø30 hole clears the foot's Ø12 tube by 9 mm all round: a tube standing on the felt would lift its
      foot 10 mm;
    - glue the right side's felt on the side itself (section 9): above the upper brace's line in full, clear of the
      backing block's place, and in the bottom compartment from 130 to 5 mm under the lower brace's line, all 5 mm clear
      of its taped edges and faces. Measured with its full lining, the speaker is the one that will be glued.

    The finish (filling, sanding, sealing the edges, paint) waits until after the final glue-up (10.6), so the speaker
    is measured in bare MDF.

## 8. Air-tightness check

Do this twice: before measuring, with the right side screwed on and its seams taped (10.4), and after the final
glue-up (10.6). The woofer and radiators are mounted (10.2).

1. Feed a 25 Hz tone at a level where the woofer moves a few millimetres.
2. Go round every joint, the posts, the cable guides, the T-nuts and the drivers' flanges. Listen through a cardboard
   tube held to your ear, or feel with a wet fingertip. A leak hisses, or you feel a draught.
3. Seal any leak from inside. While the right side is still dry, a leak at its seams means a screw is loose or the
   outside tape has lifted; seal anything else with the side off. After the final glue-up, reach the top compartment
   through the woofer's cut-out (the woofer out on its wires, as in 10.6, step 6), the middle one through a radiator's
   cut-out, and the bottom one through a radiator's cut-out and the lower brace's windows, with a 300 mm length of 8 mm
   tube pushed over the sealant cartridge's nozzle.

A second check needs no signal. Push the woofer's cone in about 5 mm by hand and hold it: both radiators move out and
stay there. If you hear a hiss, there is a leak.

**Before measuring: is the side tight enough?** A loose or leaking side shifts the radiators' tuning, and the
measurements would not show the speaker that will be glued. So, after the checks above, with the woofer alone joined
to the temporary pair (10.2) and nothing else connected:

1. Measure the impedance at the posts from 10 to 200 Hz at a low level (REW, as in section 13): the two peaks near 21.5
   and 41 Hz.
2. Take the tape off the seams and the right side off, put it back with its 16 M4 screws turned by hand into their
   inserts (10.4), tape the seams again, and measure once more.
3. The two sweeps must agree within 0.5 Hz at both peaks and within 5 % in the peaks' height. If they don't, find the
   leak before measuring. If the side itself is the cause, add the six screws that 10.4 leaves out; the board is not
   in yet and the coax's cords are still coiled loose, so the head can come off. Take the head off as head/README
   describes (the tail off, the four nuts) and turn the top's three M4 x 30 into the right side's inserts. Then lay the
   box on its back on two battens taller than the binding posts stand out, one either side of the posts, and turn in
   the bottom's three.
   Put the head back and do the two sweeps again. Before the side next comes off (10.1), take those six out again the
   same way.

## 9. Lining

Line the walls; don't stuff the box, because fibre filling slows the radiators down. The felt goes in during the
glue-up (section 7), compartment by compartment; the floor's and the right side's go in while the side is off
(section 7, step 11). Glue
10 mm polyester acoustic felt with wood glue on:

- **top compartment:** the back, both sides in full (round the backing blocks), and the top's inner face (round the
  inner cable guide);
- **middle compartment:** the back;
- **bottom compartment:** the floor between the corner blocks, under the board, with a hole round each of its two floor
  feet; and the back and the sides above the board's tallest part (128.6 above the inner floor), to 5 mm under the
  lower brace.

Leave the following bare:

- the baffle (Rw's plate is on it in the bottom compartment);
- the sides between the braces (the radiators' walls);
- the braces, and the corner blocks' tops (the board's feet stand on them).

Keep the felt 5 mm off every glue land, the right side's included: its line on the floor, the back and the top, and
its own taped edges and faces. Cut it away at each tie mount's place (section 7). This follows Troels
Gravesen's practice for vented boxes: felt on the walls, none on the front. For passive radiators the published
advice is only anecdotal: line the walls, and keep material clear of the radiators. The air budget counts the lining
as taking no air.

## 10. Crossover, drivers, feet and the final glue-up

**Order** (the design spec, section 5.1). With the right side off after the corner cuts (section 7, step 11): the drivers and
the temporary pair (10.2), the feet (10.3), the guards and the head (11). Then the side screwed on and taped (10.4),
the checks of section 8 and the measuring (`docs/measuring.md`). The crossover is refitted to the measurements; buy
the parts it names and print the board. Then the side comes off again for the board, Rw and the wiring (10.1), goes
on dry for the electrical check (10.5), and is glued for good (10.6). The guards and the head come off or are masked
for the finish (10.6), and the tuning check (section 13) ends the build.

### 10.1 The board (after the refit)

The pictures for this step:

- `box/drawings/B11_wiring_overview.png`: the bottom compartment in side section and in plan, with every run, from the
  amplifier's cable at the posts to each driver, and each run's length.
- `box/drawings/B10_wiring_board.png`: the board's parts side, and its solder side with every joint drawn as one
  coloured line.
- `box/drawings/B09_boards.png`: the board's layout.
- `box/renders/board_X_parts.png`, `board_X_solder.png`, `board_X_face.png`, `board_X_back.png`: the board with its
  parts on, from both sides, and bare.
- `box/board_X.glb`: the same board in 3D, to turn on the screen (Windows 3D Viewer).
- `box/renders/assembly_crossover_in_place.png`: the board in the box with its wires.
- `analysis/charts/21_circuit_to_build.png`: the circuit with the values to buy.

| The board, parts side | The board, solder side |
|---|---|
| ![The board with its parts](../box/renders/board_X_parts.png) | ![The board's joints under it](../box/renders/board_X_solder.png) |

1. Print `XB_GrommetTest` first, then the board with the hole size that held. If the refit changed parts, rebuild the
   board for them first (`box/board_layout.py`, `box/build_board.py`; README, "Rebuilding the files").
2. **Parts.** Each part sits on its recessed outline, with its value cut into the board beside it. Push its leads
   through the Ø2.5 holes.
   - Coils and capacitors: tie each down with two cable ties through the slots on either side, and put a dab of
     neutral silicone under the heavy coils.
   - Turn each coil the way its outline shows (lying flat, standing, or on edge). The coils are set apart or at right
     angles to each other so that they don't couple.
   - The two 20 W resistors (Rm, Rt) get no ties. They stand 6 mm off the board on their own leads, so that their heat
     goes into the air and not into the plastic. A 6 mm offcut under each one while you solder sets the height. Then
     set a bead of high-temperature silicone (red RTV, rated 250 °C or more) under each end of the resistor, from its
     body down to the board, so that it doesn't hang on its leads alone; the middle stays open to the air.
   - **No part on this board has a polarity.** Coils, resistors and the capacitors (Jantzen ECap are bipolar, Cross
     Caps are film) go in either way round. Only the wires have a polarity: see step 7.
   - **No aluminium foil or tape under the parts.** It conducts, so a lead through the board can short on it. Near a
     coil, aluminium acts as a shorted turn and lowers the coil's value: in Gravesen's tests a cored coil lost 14.5 %
     beside an aluminium plate. Foil is also too thin to spread heat. The parts that get warm are dealt with instead:
     Rm and Rt stand off the board, and Rw sits on its aluminium plate, every coil at least 50 mm from it.
3. **Solder under the board** (the side with the feet), along the coloured lines on the lower half of sheet B10. Each
   line is one joint, named as in the table below. This is soldering, not welding: use a 60 W iron or more for the
   thick coil wire.
   - **Every run is insulated; only the solder points are bare.** Push each lead through its hole, slide heat-shrink
     over it, bend it along its line, shrink the sleeve and solder the lead's end. Where a lead doesn't reach, bridge
     with insulated solid wire (single core, 1.0 to 1.5 mm²), stripped at its ends only.
   - A dot on a line, with no hole under it, is a tap: the end of one run soldered onto another run of the same joint.
     Leave the sleeve open there, or strip 5 mm of the bridge wire, and solder the end onto it.
   - The coils' leads are enamelled copper, and solder takes only where the enamel is off. Scrape it off wherever you
     cut a lead or solder onto it past its tinned end.
   - Keep every lead and joint within 10 mm of the board's underside: over the corner blocks it stands 16.6 mm off them.
   - Runs of different joints stay apart, as drawn: at least 4 mm between their centres, 8 mm between the amplifier's
     + and - runs. Where two lines cross (the dashed rings on the sheet), one passes over the other in its sleeve, and
     nothing is soldered there.
4. **Check the board on the bench with a multimeter**, before any wire goes on it. Probe a joint at any of its solder
   points. Touch the probes together first and take that reading off the low values. A capacitor reads open after a
   moment's charging.

   | between | reads about |
   |---|---|
   | IN+ hole and joint W1 | 0.26 Ω (L1) |
   | joint W1 and the WOOF+ hole | open: Rw joins them, off the board |
   | IN+ and IN- holes | open: no direct path |
   | IN+ hole and joint M1 | 6.2 Ω (Rm) |
   | IN+ hole and joint T1 | 7.5 Ω (Rt) |
   | joint M2 and the IN- hole | 3.7 Ω (L2) |
   | joint M2 and the W- hole | 1.98 Ω (L3): the mid's hot side goes to its - terminal |
   | joint T2 and the IN- hole | 0.14 Ω (L4) |
   | the IN- hole and the W+ hole; the IN- hole and the T+ hole | 0 Ω: the coax's + terminals go to the black side |
   | the IN+ hole and the W- hole; the IN+ hole and the T- hole | open |

5. **The right side off, and the board's place.**
   - Take the tape off the seams outside first; the tape on the side's edges and faces stays. Unsnap the right
     radiator's guard, take out the side's 16 M4 screws (10.4; and the top's and the bottom's three if section 8 had
     you add them, the same way) and lift it off with its radiator on it. Lay it outer face down across two battens, so
     that nothing touches the radiator's cone.
   - Take the woofer out (its eight M4 screws) and lay it face down on a cloth in front of the box. Take the temporary
     pair and the woofer's short leads out.
   - Snap a grommet into each of the board's six feet, from the board's underside. Stand the board in its place on its
     feet: centred across, 6 from each side wall, its front edge 36 behind the baffle's inner face and its back edge 33
     in front of the back's. Its feet go straight onto the six inserts set at 5.5, step 4 (take their tape off first).
     Check each through its foot's tube before the board goes in for good: the floor feet's tubes reach 58.6 above the
     floor, more than a jobber Ø2 bit (about 49 long) can, so push the long-series Ø2 bit (section 3) down the tubes,
     or a nail thin enough for the grommet's bore and at least 75 long. It must drop into the insert's thread at every
     foot; if it does not, the board is not in its place, or an insert is not where B03b puts it: find which before
     going on. An insert that misses its foot: take the board out, turn the insert out, drill its hole out Ø8 x 12,
     glue in a length of 8 mm hardwood dowel, let it set and cut it flush. Stand the board in its place again and spot
     the foot's centre on the dowel with the long Ø2 bit down the tube; take the board out, drill Ø4.7 x 10 at the mark
     and set a new insert; stand the board in once more and check that foot again. When every foot is right, take the
     board out again.
   - On its feet the board stands with its underside 54.6 above the inner floor, its parts up to 128.6, 62.9 under the
     lower brace.
   - **The tie mounts' inserts,** now, with the side off and the board out, so that no chips fall on the wired board.
     The wires are tied to the walls through screw-in mounts (step 10), each screwed into an M4 x 10 insert in bare
     MDF: on the upper brace as it is, on the back and under the top in the squares cut out of the felt for it
     (section 7). Hold each mount in its place on the wires' routes (step 10) and mark its hole, drill Ø6.1 x 12 (or
     the size your off-cut test settled, section 5), square to the face, and turn the insert in flush. The brace's and
     the top's are drilled in the 284.5 between the upper brace and the top, the back's in the 319 between the baffle
     and the back: if your drill with the bit in it is longer, use a right-angle drill attachment.
6. **Rw's plate.**
   - Check the plate against the refit's Rw: Rw lies across it, centred, its terminals sideways, with room at each end
     for its wires. Drill the plate: four Ø4.5 holes 10 in from its edges, and two M3 holes marked through Rw's own
     mounting holes, centred.
   - Fix Rw onto the plate's inner face (away from the baffle) with two M3 screws, thermal paste under it.
   - Hold the plate on the baffle's inner face, centred across, 45 to 180 above the inner floor, and mark its four
     inserts through its holes: at 70 and 190 from the left edge and 55 and 170 from the bottom edge (120 x 115 apart,
     drawing B04b). Drill them Ø6.1 x 12 (or the size your off-cut test settled, section 5), square to the baffle, and
     turn an M4 x 10 insert into each until it is flush. Mount the plate on the four 10 mm spacers with M4 x 20 pan-head
     screws, before the board is in: the board would be in the screwdriver's way. Each reaches 7 mm into its insert's
     10. Rw's top is then 27.8 from the baffle, and the board's front edge 8 mm beyond it.
   - Nothing is drilled after this. Vacuum the chips out of every compartment now, the floor's felt and the tops of
     the braces included, before the board goes in: any left inside are sealed in at 10.6, where they can buzz.
7. **Wires,** soldered onto the board: the post pair, the woofer's pair and Rw's pair on the bench, the coax's cords
   at the open side. Each cord leaves only 134 to 148 mm to spare past its run, so while you solder them the board can
   come out of the box only until the holes on its back edge stand about 5 to 10 cm past the side's plane: prop it
   there, level with the floor, where you can reach its underside.
   - Each hole along the board's back edge takes one wire, and the board names it under the hole; the two RW holes are
     on its front edge.
   - Red is +, black is -, all the way from the amplifier. Cut each wire as section 2 gives it: the post pair 0.15 m
     each into IN+ (red) and IN- (black); the woofer's pair, red 0.95 m and black 1.20 m, into WOOF+ and WOOF- (they run
     different ways to its two terminals, step 10); and Rw's pair, 0.20 m each, into the two RW holes (their free ends
     go onto Rw's terminals once the board is in, step 9).
   - The coax's two flat twin cords come from the head: W (the cone) and T (the tweeter). First feed them down from the
     top compartment, through the woofer's cut-out, along the back wall: through the upper brace's Ø16 hole, then
     reaching in through the open side, through the lower brace's: the coax's two cords take 0.85 m each inside the
     box, from the top's outer face to the board (section 11). In each cord, the conductor with the stripe or rib (or
     the red one) is the + one, at both ends. Wire each cord plainly, + to + and - to -: the marked conductor goes to
     the W+ or T+ hole here and to the + terminal on the coax.
   - **Finding a driver's + terminal.** It is marked + or red. If one isn't, touch a 1.5 V battery to the woofer's
     terminals (or the coax cone's) for a moment. When the cone moves out, the battery's + is on the + terminal.
     Never do this on the tweeter. SICA's datasheet shows no terminal markings: check the coax itself, and if its
     tweeter terminals carry no mark, ask the seller.
8. **The board in,** through the open side, its wires on, the woofer's pair fed up through both braces' holes beside
   the cords. Set it on its six feet over the inserts. Drop an M3 x 14 pan-head screw with an M3 washer down each
   foot's tube, from the board's face, and turn it into the insert: the floor feet's screws sit 54 mm down their tubes
   (the block feet's 16), so use the PH1 bit on its 75 mm extension in the stubby ratchet. Tighten until the washer
   just meets the rubber, no more: the screw then reaches 6.9 mm into the insert's 8, its tip inside it.
   - The board rests on the rubber: each tab sits between the grommet's two flanges, which keep it off the screw's head
     and off the MDF, so the box's vibration reaches the parts only through rubber, damped. Overtightened, the flanges
     squash flat and pass it on.
9. **The posts and Rw.** IN+ (red) goes to the red (+) post's stud inside, and IN- (black) to the black one's. They
   do not cross: hole IN+ is left of hole IN- seen from the front, and the red (+) post is the left one too (sheets B10
   and B11). Then solder Rw's
   pair onto its two terminals, either way round: they face sideways, above the board's front edge, and the iron
   reaches them from above.
10. **The woofer's pair,** up the back wall through both braces' holes, then tied down to the walls with cable ties
    through the screw-in mounts, every 100 to 150 mm, so that nothing hangs free to buzz. Each mount is screwed into
    the M4 x 10 insert set for it at step 5, in bare MDF, with its M4 pan-head screw (section 2): nothing is drilled
    now.
    - red (WOOF+): from the upper brace's hole forward along the brace's front-to-back bar to the baffle, along the
      front rail to under its terminal, and up the baffle's inner face to the cut-out's lower edge;
    - black (WOOF-): on up beside the back wall with the coax's cords to under the top, along the back wall past the
      inner cable guide (clear of its lip), forward under the top to the baffle, along it to over its terminal, and down
      the baffle to the cut-out's upper edge.

    Tie the coax's cords to the back wall too, on their way up. **Stop the ties 100 mm short of each terminal, and do
    not trim the wires:** the red's last mount is on the upper brace's front rail, where the wire turns up the baffle,
    and the black's under the top, 45 behind the baffle. Past it each wire runs free to its terminal with about 100 mm
    (red) and 120 mm (black) to spare: the woofer's service loop. The + terminal is the lower left one, 22.5° left of
    straight down seen from the front, and the - terminal the upper right one. Crimp a push-on connector (section 2)
    onto each wire's end, hold the woofer in front of its cut-out, turned as in 10.2, step 1, and push the connectors
    on, red to +. Mount the woofer as in 10.2, step 1 (foam tape, eight M4 x 20). Then, through the open side, fold each
    wire's spare into a flat loop beside its last mount and hold it with one tie through that mount, clear of the cone
    and the basket: the red's on the brace, and the black's laid flat along the top's underside, folded back toward the
    back wall. The black's last tie sits only 22 mm above the top of the basket's widest part (Ø203) on its line; left
    hanging, its loop, about 120 mm folded in two, would drop about 60 mm, onto the basket. Close that tie until it
    holds the loop's two sides together, no tighter: once the side is glued the cut-out is the only way in, and the
    woofer, unscrewed and drawn out slowly, pulls its loops through their ties and comes out on its wires (10.6,
    step 6).
11. **Check at the posts**, before the side goes back: the red post to the board's IN+ hole and the black post to its
    IN- hole read 0 Ω, and the red and black posts read about 5.1 Ω: L1, Rw (1.5 Ω) and the woofer's coil (3.3 Ω) in
    series, since every other path is blocked by a capacitor. About 3.6 Ω means that Rw is bridged: find out why, since
    without it the bass network resonates and the load falls to 1.8 Ω. Open means a wire is off; near 0 Ω means a short.

**The board's joints**

| joint | leads and wires joined |
|---|---|
| in | the red wire from the red (+) post (hole IN+), L1, Rm, Rt |
| W1 | L1 (other lead), one Rw wire (hole RW) |
| W2 | the other Rw wire (hole RW), C1, the red wire to the woofer's + terminal (hole WOOF+) |
| M1 | Rm (other lead), C2 |
| M2 | C2 (other lead), L2, L3 |
| M3 | L3 (other lead), C3, the W cord's plain conductor, to the coax's W (cone) - terminal (hole W-) |
| T1 | Rt (other lead), C4 |
| T2 | C4 (other lead), L4, C5 |
| T3 | C5 (other lead), the T cord's plain conductor, to the coax's T (tweeter) - terminal (hole T-) |
| gnd | C1, L2, C3, L4 (other leads), the black wire to the woofer's - terminal (hole WOOF-), the black wire from the black (-) post (hole IN-), the W cord's marked conductor, to the coax's W (cone) + terminal (hole W+), the T cord's marked conductor, to the coax's T (tweeter) + terminal (hole T+) |

That puts L1 and Rw in series with the woofer, and C1 across the woofer; Rm and C2 feed the mid's filter (L2, L3, C3), and Rt and C4 the tweeter's (L4, C5).

**The coax is wired reversed on purpose.** Both its mid and its tweeter take the network's hot side on their - terminal:
joints M3 and T3 go to the W- and T- holes. "REVERSED ON PURPOSE" is cut into the board under those holes. The
crossover was fitted with that polarity; wired normally, the mid and the woofer cancel round 220 Hz. The reversal is
made on the board, so the cords themselves are wired plainly, + to +.

### 10.2 Drivers and the temporary pair (with the right side off, before measuring)

**Before the drivers go in, drill the guards' sockets** (section 11, step 1): the drilling templates sit in the empty
recesses.

1. **Woofer.** Put foam tape on the back of its flange. Turn it so that its red (+) terminal is in line with the T-nut
   hole at (88.1, 516.8), 22.5° left of straight down seen from the front, and its - terminal in line with the one at
   (171.9, 719.2), 22.5° right of straight up. For the measuring, push a short red lead onto its + terminal and a black
   one onto its - terminal (about 0.3 m each, a push-on connector crimped on each: section 2); after the refit the
   board's wires take their place (10.1). Lay it in its recess and drive eight M4 x 20 into the T-nuts. Tighten
   crosswise, firmly but not hard, until the metal ring of the frame is level with the baffle's face (the rubber surround
   stands about 7 mm in front of it, as it should): the T-nuts sit in 12 mm of MDF.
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

   Fit each radiator into its recess with foam tape and eight M4 x 20, tightened crosswise until its frame's ring is level
   with the side's face (its surround stands 8.8 mm in front): the left one in the box, the right one onto the right side while it is off.
3. **The temporary pair.** About 1.1 m each of red and black, from the posts' studs inside (red on the red post) up
   through both braces' wire holes into the top compartment and out through the woofer's cut-out, where lever
   connectors join it to the driver being measured (`docs/measuring.md`). It comes out again when the board goes in
   (10.1).
4. **Battery check.** With the woofer's leads joined to the temporary pair, hold a 1.5 V cell on the posts, red to +:
   the woofer's cone moves out.

### 10.3 Feet

Print the feet and try one first (section 12). Fit them now, before the guards and the head, with the box upside down
on its top on a blanket: the top is the one face with nothing standing proud of it yet.

1. Press the two pads into the pockets in the foot's bottom, hollow sides facing each other. The gel is tacky and the
   pocket holds it sideways: no glue.
2. Glue a steel pin 8 mm deep into the Ø6.1 hole in the foot's top face with epoxy (open the hole with the Ø6.0-6.2
   drill first if the try-out's pin would not go in), and leave it to set. The other 8 mm go into the box's Ø6.5 hole
   without glue. Each pin sits 20 from its bolt towards the box's middle: behind the bolt on a front foot, in front of
   it on a back foot.
3. Put a drop of medium-strength threadlocker on the bolt's thread. Use the low-headed **M8 x 30** at the back and the **M8 x 50** at
   the front, each on its DIN 9021 washer, put through the foot's counterbore from the pads' side.
4. **Each foot to its own corner.** The letters cut into its top face name the corner seen from the front with the
   speaker standing: FL front left, FR front right, BL back left, BR back right. With the box upside down and facing
   its baffle, the left corners are on your right. A foot swapped side to side or front to back either will not seat
   on its pin or puts its pads under the box instead of out past the side. But a foot on the diagonally opposite
   corner, turned 180°, seats with its pads out past the side and looks right: only its letters (read them before it
   goes on) and the tilt check (step 5) catch it. Set the foot on the box's bottom, which now faces up, top face down,
   its pin in the pin hole and its pads reaching out past the side face, and screw the bolt into the E-nut by hand.
   Tighten with the torque screwdriver to **1.5 Nm**, never by feel: the zinc E-nut pulls out of the MDF if it is
   pulled hard, and printed plastic under a tight bolt slowly gives way. A bolt on the threadlocker holds at that
   torque.
5. Turn the speaker the right way up and stand it on its feet. Check the angle with the gauge held upright on the
   baffle's front face, below the woofer: it should read 4.0° from vertical, leaning back. If it does not, the floor is
   not flat, a pad is not seated, or a foot is on the wrong corner (check the letters). There is nothing to adjust.

### 10.4 The right side on, for the measuring

1. Put the right side back on its taped edges, the witness lines matched, and turn the 16 M4 x 30 that the feet and
   the head leave reachable into their inserts, by hand with the 2.5 mm hex key: the baffle's 6, the back's 6 and the
   braces' 4. The top's
   3 and the bottom's 3 screws into the right side stay out from here on: the head's base plate is in the way of the
   top's front two (its edge passes 2.5 mm from their centres), the bottom's go in from below, where the feet hold the
   box only 15.80 mm off the floor at the back, and the top's back one, which could be reached, stays out with them so
   that the side is held the same way every time. If the tightness check fails at the side, section 8 says how to add
   them. Screws, not clamps: they pull the frame onto the side's edges, so the side behaves like a glued one.
2. Tape its four seams on the outside with packing tape.
3. Do the checks of section 8, the tightness check at its end included, and measure (`docs/measuring.md`). The side
   goes on once and stays on for the whole session: the drivers are swapped through the woofer's cut-out.

### 10.5 The side on dry, and the electrical check (after the board is in)

1. Screw the right side on again as in 10.4, its seams taped.
2. **Battery check.** Hold a 1.5 V cell on the posts, red to +: the woofer's cone moves out, and the coax's cones kick
   in briefly (their capacitors pass only the moment of contact). That is the reversal above, not a fault.
3. **The finished speaker against the refit.** Measure the impedance at the posts and the response at M0 as
   `docs/measuring.md`, section 8, describes, check the polarity, and listen briefly at a low level. Compare it with
   what the refit predicted; its prediction comes with it.
4. Glue only when all of it matches: once the side is glued, a wiring fault cannot be reached.

### 10.6 The final glue-up, the air check again, and the finish

1. Take the tape off the seams outside first. Then take the right side off again, its radiator on it and its guard
   off, and lay it across the battens. Take the packing tape off its edges and faces now, and wipe off any adhesive it
   leaves. The tape's thickness, about 0.05 to 0.1 mm on each face, is the space the epoxy's glue line fills.
2. Rehearse the fit dry with a helper: the side slides in as a plug onto four edges and three other faces at once.
   Have its 16 M4 screws (10.4) and the 2.5 mm hex key ready.
3. Mix the slow epoxy (30 to 60 minutes' working time) and spread it on both mating faces: the side's four edges and
   the frame's faces they meet (the baffle's, the back's, the bottom's and the top's), and the side's faces at the two
   brace ends and the right backing block, with the faces they meet (the corner blocks stand 1 mm clear of the side,
   section 5.5, and take none). Keep it off the felt and out of the inserts' threads.
4. Set the side in, the witness lines matched, and turn the 16 M4 screws back into their inserts, the brace screws
   included, firmly but without crushing the MDF. The top's and the bottom's three stay out, as in 10.4: epoxy needs the
   parts held in contact, not pressed hard, and the side's fit between the top and the bottom holds those two joints.
   Wipe the squeeze-out off outside. Epoxy fills gaps and seals, and it does not foam into the box as polyurethane glue
   would.
5. Let it cure as its label says (a day at room temperature, at least), then do the air-tightness check of section 8
   again.
6. **Finish.** Mask the woofer, the radiators and the head, or take them off with the guards; the head's cords run
   into the box, so lift it only as far as they allow.
   - The woofer comes out on its wires: unscrew it and draw it out slowly, so that its loops pull through their ties
     (10.1, step 10), then pull its connectors off. When it goes back, push them on, red to +, and through the cut-out
     tuck each loop back under its tie at the last mount, leaving the wire just long enough to hold the woofer in front
     of the cut-out.
   - If you round the edges, leave the top's front and side edges sharp where the drilling guide's lips bore on them.
   - Fill the screw heads, the six empty screw holes of the top's and the bottom's screws into the right side (for
     the bottom's, lay the box on its back on the battens as in section 8, the head off), and any gaps; sand, and
     blend the right side's corner cut into the others with a light sanding.
   - Seal the cut edges before the primer: every panel edge, the routed cut-outs and above all the three faces of each
     corner cut, which soak up paint and raise their fibres. Brush on PVA thinned 1:1 with water (or a sanding sealer),
     let it dry, sand lightly with 240 grit, and give the corner cuts a second coat.
   - Prime and paint, keeping paint out of the T-nuts and E-nuts.
7. Put back what came off, and do the tuning check (section 13).

## 11. Guards and head

1. **Guard sockets.** Drill these before the drivers go in (10.2). Set the lip of `BX_WooferTemplate` in the woofer's
   recess and that of `BX_RadiatorTemplate` in each radiator's (the frames lie flush, so there is no edge to hug), the
   pointer straight up and the notches on the level line, and drill through it, Ø10 and 13 deep, measured from the MDF:
   the template is 12 thick, so set the stop at 25 from its outer face:
   - three on the baffle, at (130, 492.5), (17.2, 673) and (242.8, 673). The guard's side arms rise 26° (64° from
     straight up), so the upper two stay 6.6 mm clear of the corner cuts and 10.2 from the side edges, and
     every hole leaves 3 mm of MDF to the woofer's recess;
   - four on each side, at (76.4, 238.4), (242.6, 238.4), (76.4, 404.6) and (242.6, 404.6), again 3 mm
     off the recess; the right side's while it is off.

   Glue a `BX_Socket` into each; snap the guards on once the drivers are in. **Room for the cones:** the guards' arms
   stand 31 mm in front of the MDF. The woofer's surround stands 7.1 mm proud, so at its rated 12 mm travel its foremost
   point comes to 19.1 mm (11.9 to spare) and at 18 mm, half as much again, to 25.1 (5.9 to spare). SB publishes no
   mechanical limit for it. The radiators' surround stands 8.8 proud: 19.8 mm at their 11 mm mechanical limit, 11.2 to
   spare.
2. **Head.** Follow [`head/README.md`](../head/README.md): measure the finished box's width and rebuild the drilling guide
   to it.
   1. Lay `CH_DrillGuide` on the top against the baffle, and drill the four Ø8.5 x 15 E-nut holes through it: at 30
      and 230 from the left edge, and at 116.5 and 206.5 from the front edge.
   2. Fit the E-nuts.
   3. Glue the outer `CH_CableGuide` on the cable hole, and feed the coax's cords down through it into the top
      compartment. Leave 0.85 m of each inside the box, measured from the top's outer face: enough to reach the board
      on the floor (10.1). Until then they stay coiled in the top compartment, where the measuring joins them to the
      temporary pair (`docs/measuring.md`).
   4. Seat the head on its gel pads and studs.

## 12. Feet and tilt

The box stands on four printed feet, one at each corner, each on two gel pads, and leans back 4° (the
owner's choice of 2026-12-27). Over the 296 mm between the front and back feet (centre to centre), 4°
takes 296 x tan 4° = 20.70 mm, so the front feet are 20.70 mm taller than the back feet, and the tilt is built into
them. Each foot's top face is 4° off its bottom face, rising towards the front, so it lies flat on the tilted box while
the pads lie flat on the floor. The height of a foot is measured from its bottom face to its top face along the bolt:
back feet 14.80 mm, front feet 35.50 mm. A pad stands 1 mm out of its pocket, so the box's underside is 15.80 mm
above the floor at the back. The front feet are as tall as they were at the 2° tilt: the extra lean comes from the back
feet, which are 10.4 mm shorter (the owner's choice of 2026-12-27). So the tweeter stays where it was, at 905 mm (906
before).

**Where they stand.** The bolts sit 32 mm in from the side faces and from the front and back faces, over the corner
blocks: 196 apart across and 296 front to back. A front foot's top is a 60 x 60 square with R6 corners, centred on and square
to the bolt, its edges 2.0 mm inside the box's faces. A back foot is too low to flare out from that to its pads
without supports, so its top is 75 wide: 33 inboard of the bolt and 42 outboard, 10 mm past the side face, where it
shows as a small ledge. From it the foot flares down and out to the pads' face, whose
outline is 99.5 x 67.9 (the pads' pockets grown 2 mm). The pads are the project's bean gel pads, laid across the box
side by side, their hollow sides facing, and they are the only thing that touches the floor. They sit with their
waist 4.5 mm outboard of the bolt: their outer ends 20 mm past the side faces, their inner ends 75 mm inside them, and
front to back they end 0.3 mm inside the box's faces. So the feet are outriggers, the footprint 304.5 mm wide (the box
is 260). The pads' middle stays under the box: standing still, the weight sits inside the box's footprint and the bolt
carries no bending; the outer ends take load only as the speaker starts to tip. The four feet are therefore four
different parts, a left foot the mirror image of a right one, each lettered for its corner (10.3).

**How far it tips** (an estimate: 30 kg, the centre of gravity about 515 mm above the floor): sideways at about 16.3°
(41 N pushed at the head's top), forward at 18.8° (48 N) and backward at 19.6° (50 N). Sideways is the weak direction,
as before. The lean itself costs about 1.5° backward against the 2° box (21.1°) and gains 1.8° forward; the short back
feet, instead of taller front ones, give 0.4° back in every direction.

**First, measure one bean of the batch you will use.** Pads from another seller may not match 95 x 24 x 2, and the
pockets allow 0.25 mm all round. The pads' sizes are set in `head/layout.py` (`BEAN_L`, `BEAN_W`, `BEAN_WAIST` and
`PAD_T`), and both the head's pocket and the feet's pockets read them: if your beans differ, set them there and rebuild
the feet (and the head) before printing.

Then press one bean under about 4 kg (a full 4 litre bottle of water on a flat board) overnight. Measure its thickness
with a caliper before and after. If it has lost 0.5 mm or more, the pads still carry the box, but with too little margin
against the gel's creep and the four-times load (below). Then give them more: in `box/box_layout.py` set
`FEET['pocket']` to 0.5 and `FEET['h_back']` to 14.3. The pockets are then 0.5 deep and the pads stand 1.5 mm out; the
feet become 14.30 mm (back) and 35.00 mm (front) tall, so the box stays 15.80 mm up at the back. The holes, bolts and
pins stay. Run `box_layout.py` and `box_drawings.py` again, and rebuild the feet from `box/` with Blender 5.3:

```bash
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ../head/closed_head.blend --python-exit-code 3 --python build_feet.py
```

It writes `box/print/BX_FootFrontLeft.stl`, `BX_FootFrontRight.stl`, `BX_FootBackLeft.stl` and `BX_FootBackRight.stl`
again and checks them; with `--python-exit-code 3` a failed check ends it with an error, so the old files are never
taken for new ones. One of its checks is the flare: no face flatter than 44.5° from the bed. Checked 2026-12-27 for
this recipe (pocket 0.5, back feet 14.3 mm): the feet's flare is then 46.5° at the back, inside
build_feet's 44.5° limit, and the flattest face of all is the pin hole's 45.1° cone. Print those files. Update the feet's numbers in this guide,
their masses (`box/feet_report.json`) and the box's tests with it.

**Printing.** PETG, top face down on the bed, no supports. The body flares out as it rises, never more than 45° from
upright; the pockets and the counterbore open upwards, so the washer's seat prints flat on solid layers; the pin hole's
roof is a 90° cone; the letters are cut 0.6 mm into the top face. In the slicer, put a modifier cylinder Ø29 on the
bolt hole, through the foot's full height, with 100 % infill, so the whole washer bears on solid plastic; 30 % infill
elsewhere. Printed solid, a back foot is 93 g of PETG and a front foot 213 g (`box/feet_report.json`); with the 30 %
infill they weigh less (the slicer gives the weight at your settings). Print one back foot first and try it: the two
pads must press fully into their pockets and stand 1.0 mm proud of the foot's face, and the bolt's head, on its washer
in the counterbore, must sit below the pads' face (by design 1.0 mm inside the foot's face: a straight edge laid across
the pads must not touch it), and a steel pin must go 8 mm into the Ø6.1 hole in its top face. A printed hole may come
out small: if the pin will not go in, open the hole with a Ø6.0-6.2 drill (the epoxy fills the gap).

**Fitting.** The feet go on before the guards and the head, with the box upside down on its top: section 10.3.

**Load.** The speaker weighs about 30 kg (an estimate: MDF 15 kg, the head 6.6 kg, the drivers and crossover about
9 kg), so each foot carries about 75 N. The feet are sized for four times that, about 300 N a foot, for an uneven floor
or a knock while the speaker is moved; the plastic carries that at about 0.1 MPa, far under what PETG takes. What
limits a foot is the bolt: hence the large washer, the torque and the threadlocker.

On these feet the tweeter's centre is 905 mm above the floor and the woofer's 674. The tweeter's axis reaches 1045 mm at
2 m, 1115 at 3 m and 1150 at 3.5 m. Ears at 0.9 to 1.1 m at 3 m sit 0.3° to 4.1° below it, where the modelled response
is within 0.3 dB of the one on the axis.

## 13. Tuning check

The box is tuned to 29.6 Hz by the 35 g on each radiator (10.2). This check shows whether the built box came out there.

**How to measure.** Measure the impedance at the binding posts from 10 to 200 Hz, at a low level: REW's impedance
measurement (an audio interface with two inputs and a reference resistor, as REW's help describes it) or a
ready-made impedance meter.

**What to read.** The classic shape, two peaks with a dip between them, shifted a little by the crossover. Look for:

- a peak near 19.5 Hz (about 35 Ω);
- then the dip, near **27.75 Hz** (about 7 Ω);
- then a second peak near 36 Hz (about 16 Ω).

That dip sits about 2 Hz below the tuning: with the crossover as listed it reads 27.75 Hz when the box is tuned to
29.6 Hz. The tolerances of the crossover parts move it by about 0.1 Hz. Above the second peak the curve falls to its
lowest point, 3.3 Ω near 72 Hz: that belongs to the crossover, not to the box.

**What to do.**

- Within ±1 Hz of 27.75 Hz, leave it as it is.
- Too high: add mass. Too low: take some off. About 10 g on each radiator moves the dip by 1 Hz (adding lowers
  it). Change both radiators by the same amount.
- A box 1 L smaller raises it by about 0.15 Hz.

**Woofer alone (optional).** Measured at the woofer's own terminals, with nothing else connected, the classic shape
shows: peaks near 21.5 and 41 Hz (34 to 37 Ω), with the dip between them near 29.4 Hz, the box's tuning.

**Rub check.** Play a 25 to 35 Hz tone, fairly loud, and listen at each radiator for scraping or rattling. The weights
hang on a horizontal axis.

## 14. Why it is built this way

The rulings behind these sizes are recorded in the working plans (`docs/superpowers/plans/`), which are kept with the
working notes and are not part of the public copy, and in the design specs in `docs/superpowers/specs/`, the last of
them `2026-12-26-crossover-on-the-floor-design.md`. These are the ones that matter for building:

- **The crossover lies on the floor.** Until 2026-12-26 it stood on two boards on the back wall of the top
  compartment, behind the woofer. On the floor it frees the whole top compartment for felt (its back had to stay bare
  for the boards, and Rw's plate took a patch of the right side), which is the main gain. It also puts the board far
  from the woofer's magnet and next to the binding posts, and lowers the speaker's centre of gravity by about 58 mm.
  At bass frequencies the pressure inside is nearly the same everywhere, so the board's place hardly changes how much
  the back wave shakes it.
- **One board, on all four corner blocks.** At 250 long it reaches from the front pair of blocks to the back pair, so
  each corner foot lands on a block; two more feet at mid-length stand on the floor and stop the plate sagging and
  singing under the iron coils. Two boards would each have had one end over the open floor, 38 mm lower.
- **Rw on the baffle, beside the board.** It is the one wall in the bottom compartment with room, and beside the board
  its heat rises past it, not into the PETG. A long 100 W sine near 73 Hz turns 50 W into heat in Rw, a sine
  within the 60 W test-tone ceiling up to 30 W, pink noise at the speaker's 120 W rating 11 W; music at 10 W, about
  1 W. Keep test tones under 15.5 V.
  Every coil is at least 50 mm from the plate.
- **The right side goes on last, and is glued.** There is no hatch, seal or extra panel; the cost is that the crossover
  can never be reached again without cutting the box open (the owner's decision: film capacitors, air and iron coils and
  wirewound resistors rarely fail). A side kept removable for good, on its inserts and a gasket, was not chosen: one
  radiator wall would never be glued to the braces or the box, so it would be less stiff, and its seal would rest on the
  gasket. The side is cut exactly like the left one, not undersize, so that it seals while you measure, and the packing
  tape on its edges is the epoxy's glue line. Its inserts serve only the dry fits before the glue.
- **Threaded inserts, not screws straight into the MDF** (the owner, 2026-12-26: "I prefer not to insert screws
  directly onto mdf but via wood inserts"). Every screw that went straight into the MDF now goes into an insert: the
  board's six feet (M3 x 8), and the 22 of the right side, Rw's plate and the cable-tie mounts (M4 x 10). The other 33
  panel-joint screws go in once and are glued in, and stay chipboard screws. The right side goes on and comes off
  several times before it is glued (sections 6 to 10), and a machine screw in an insert holds the same each time. The
  seller gives no hole size: the drawings start from Accu-Components' chart for comparable inserts, and the off-cut
  test (section 5) settles it, as for the E-nuts. Nor does it give the threaded length: each screw length here is from
  the screw's reach into its insert, and the same test shows how much of that the hex socket leaves unthreaded.
- **Screws, not clamps, while measuring.** Screws pull the frame onto the side's edges, so it behaves like a glued
  one. Clamps press it against the brace ends but leave its edges loose: they leak, which shifts the radiators'
  tuning, and they let the radiator's wall rattle. Hence the repeat sweep (section 8): the measurements must show the
  speaker that will be glued.
- **Slow epoxy for the last panel.** The side slides in onto four edges and three other faces at once. PVA's 5 to 10
  minutes is not enough, and it fills gaps poorly; epoxy fills gaps, seals and does not foam into the box.
- **A cross in each brace.** A "+" ties the middles of opposite walls, the baffle to the back and side to side, and the
  middles are where a window brace gives way; an "X" would tie the corners, which the walls already hold stiff. Bars
  25 wide rather than 35 like the rails: a 25 x 19 bar is far stiffer along its length than the panels it ties, and it
  keeps 40 % of the section open. The router guide is made for a top-bearing pattern bit because that fits any router,
  while guide bushes differ by make.
- **The box's height comes from the 50 L of net air.** It was 750 tall, then 760 when the corner blocks took 0.55 L,
  then 771 when the walls went from 18 to 19 mm (owner), then 774 when the braces' crosses took 0.36 L: at 771 the
  net air would have been 49.80 L, only 0.10 L from the edge of the ±0.3 L then allowed, with the refit still to change
  the parts. The SB23MFCL45-4, flush in the baffle, takes it to 49.45 L (2026-12-27): 7.7 mm more height would restore the
  50 L, for less than 0.1 Hz of tuning, so the height stayed. The woofer is placed from the top, and the board and Rw's plate from the inner floor, so each added height
  went in between them.
- **The feet reach past the sides.** Their bolts stand 32 mm in from every face, and their pads reach 20 mm past the side faces. The feet print top face down without supports, so no face may
  lean flatter than 45° from the bed; at the back feet's 14.8 mm that lets the pads' rim go only about 14 mm past the
  top face's edge, so their tops reach 10 mm past the side face (47.5° at the flattest). A front foot's square top and a back foot's wider one keep the flare at 45° where a
  round one would not.
- **The corner cuts sit on backing blocks.** The cut's plane passes 11.5 inside the box's inner corner, so without a
  block it would open the box. 40 x 40 rather than the floor's 60 x 60: 60 would reach over the woofer's cut-out and
  onto its top T-nuts.
- **T-nuts, not wood screws.** Wood screws in MDF strip after the drivers have been taken out twice.
- **The screws clamp the glue; they are not the joint.** A bead of sealant on every inside joint makes it airtight;
  on the right side, the epoxy does.
- **The braces stop at the drivers.** The upper brace's top face sits 303.5 below the top, a height of its own: it
  was set just under the woofer's lowest T-nuts when the woofer sat 55 mm lower, and stayed when the woofer moved up
  (the woofer's cut-out ends 64 above it), so the radiators kept their places. The radiators sit between the braces
  with 6 mm round their keep-out. The lowest panel resonance is 426 Hz, close to an octave above the 220 Hz
  crossover. The calculation treats the panel edges as simply supported, so the real figure is higher.
- **The woofer lies flush** (the owner, 2026-12-27). Its frame is 8.5 thick, so the recess leaves 12 mm of the 22 mm
  baffle behind it, enough for the T-nuts' 8 mm barrels. It also moves the woofer 8.5 mm further back: its acoustic
  centre is 31.4 mm behind the coax's, 7.3° of phase at 220 Hz, which changes the sum by under 0.1 dB.
- **No screws from the top into the baffle.** The woofer sits so near the top that a 50 mm screw there would come out in
  its cut-out. The joint is glued along its whole length and to the backing blocks.
- **One resistor instead of a compensation network.** Rw damps the resonance between L1 and the woofer's moving mass.
  The three-part network it replaced followed the box's own roll-off more closely but cost about € 68 more a speaker
  (`docs/sound-design.md`, section 4).
- **The 4° tilt** (the owner, 2026-12-27) moves the coax 16 mm back from the woofer as seen from the front, about half of
  the woofer's 31 mm. In sound it is worth under 0.1 dB at the crossover: it is a matter of looks and aim.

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
  four-prong tee nuts (5.6 mm) <https://www.mcmaster.com/tee-nuts/thread-size~m4/>; Accu-Components' pilot hole chart
  for threaded inserts in wood, as the starting sizes for the M3 and M4 inserts (4.6 to 4.8 and 6.0 to 6.2)
  <https://accu-components.com/de/p/505-selftapping-threaded-insert-pilot-hole-size-charts-for-metal-plastic-wood>.
- The threaded inserts: the owner's listing, ALL-NUT B063, 304 stainless, hex drive, M3 x 8 and M4 x 10 among its sizes,
  with no outside diameter or hole size <https://de.aliexpress.com/item/1005007131126638.html>; the owner's first
  listing, zinc, flanged from M4 up <https://de.aliexpress.com/item/32867372203.html>. The machine screws: ISO 7045 (pan
  head, cross recess; M3: head Ø6.0), ISO 10642 (countersunk socket head; M4: head Ø8.96, 2.5 mm key) and ISO 7089
  (washers); ISO 4032 (hexagon nuts: height 2.4 for M3, 3.2 for M4), for the least thread a screw should hold on in an
  insert (section 5).
