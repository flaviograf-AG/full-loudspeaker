# Crossover on the floor, a cross in the braces, feet further out: design

Status: approved by the owner 2026-12-26; its amendment (section 8: the feet past the sides, the braces' router
guide) approved the same day. Build plan: `docs/superpowers/plans/2026-12-26-crossover-on-the-floor.md`.

## 1. Intent

Owner, 2026-12-26: "I am not happy with the location of the crossover: behind the woofers back where it receives more
backward energy. It also impacts our ability to insulate that section. I would rather have the board flat at the bottom.
I am also not fully satisfied with the bracing design as it could contain, for example, a cross in the braces. I also
believe the feet and their centers could be pushed fwd at the front and backwards at the back to achieve greater
stability."

On how the crossover is reached at the bottom: "for the measurements we leave one side panel temporarily open and hold
together during tests with clamps"; after the refit, the side "is glued"; and, to the rest of the proposal (the right
side, one board on the corner blocks, Rz moved down, the feet about 300 mm apart), "I agree with the rest".

What the change buys:
- **Lining behind the woofer.** Today the back wall of the top compartment has to stay bare for the two boards, and Rz's
  plate takes a patch of the right side. Moving them frees the whole top compartment for felt. This is the strongest
  reason.
- **The crossover away from the woofer.** At bass frequencies the pressure inside is nearly the same everywhere, so the
  board's position hardly changes how much the back wave shakes it. What does change is that the board ends up far
  from the woofer's magnet, and next to the binding posts.
- **A lower centre of gravity**, by about 58 mm (section 5.5).
- **Stiffer braces** and **feet further apart** front to back.

## 2. Goals, non-goals, anti-goals

Goals:
- The crossover lies flat on the floor of the bottom compartment, resting on the four corner blocks. Rz's aluminium plate
  is in the bottom compartment too.
- The top compartment is lined: its back, both sides and the top's inner face.
- Each brace gets a "+": a bar front to back and a bar side to side.
- The feet stand 32 mm in from the front face and from the back face.
- The right side stays off until the crossover has been fitted after the refit. It is screwed on dry for the
  measurements, then glued for good.
- The sound is unchanged: the drivers' positions, the crossover's parts, the 2° tilt, the tweeter at 906 mm and the 50 L
  of air all stay.

Non-goals:
- Reaching the crossover after the final glue-up (the owner's decision).
- Changing the crossover's parts or the sound model.
- Sideways stability, which is unchanged (section 5.5).

Anti-goals:
- A glued-last side that leaks or buzzes.
- A measurement that does not represent the finished speaker, because the side was loose or leaking while measuring.
- Coils near aluminium, or Rz's heat rising into the printed board.

## 3. Constraints (as the project stands, `box/box_layout.py`)

- Box 260 × 360 × 771, inside 222 × 319 × 733. The sides sit between the baffle and the back, and the top and bottom
  are caps over everything. A side is therefore a plug: when it goes on last, its four edges slide into a fixed frame.
- The bottom compartment is 188.5 tall, from the floor to the lower brace's underside. A corner block (two 19 mm MDF
  squares, 60 × 60 × 38) stands in each of its four corners. The binding posts are on the back, 81 above the floor
  (100 above the bottom face), with studs 13 mm inside.
- The boards stand on printed feet with the owner's M3 screw-through grommets (standoff 16.6, `BOARD_FEET_STANDOFF`).
- Rz takes 64 W from a 100 W sine at 50 Hz, which is over its 50 W rating; the guide already warns against long
  full-power sines. Held to the woofer's travel it takes 33 W, and from 10 W of pink noise (music) 0.77 W
  (`analysis/tests/test_parts_round.py::test_hot_resistor`). Every coil stays at least 50 mm from aluminium (guide,
  section 14).
- Net air must stay within 50.0 ± 0.3 L (`problems()`). The feet spec (2026-12-25, section 2) declared the 771 mm height
  final; this change reopens it (section 5.4).
- The printer is a Kobra 3 Max, bed 420 × 420 (`head/README.md`, Printing), so a 250 × 210 board prints in one piece.
- The two current boards hold 52,500 mm² between them (210 × 106 and 210 × 144).

## 4. Approaches

### 4.1 Reaching a crossover at the bottom

- **Rear hatch ("drawer").** An opening in the back of the bottom compartment, whose cover carries the binding posts,
  with the board on a tray that slides in over the corner blocks. It keeps the crossover serviceable for good. The cost
  is a large removable panel in the back and its seal. This was my first proposal; not chosen.
- **Hatch in the bottom.** The board hangs on the cover's inner face. The speaker has to be tipped over to reach it,
  and the opening between the corner blocks limits the board to about 180 × 180. Not chosen.
- **One side off until the refit, then glued (owner, chosen).** The board goes in through the open side; there is no
  hatch, seal or extra panel. The cost is that the crossover can never be reached again without cutting the box open.
  Film capacitors, air and iron coils and wirewound resistors rarely fail.
- After the refit: **glued** (owner, chosen), or kept removable with threaded inserts and a gasket. The removable
  version was not chosen: one radiator wall would never be glued to the braces or the box, so it would be less stiff
  and its seal would depend on the gasket.

### 4.2 The cross

- **"+" (chosen).** It ties the middles of opposite walls, the baffle to the back and side to side, and the middles are
  where a window brace gives way. An "X" ties the brace's corners, which the walls already hold stiff.
- **Bars 25 wide (chosen)** rather than 35 like the rails. A 25 × 19 MDF bar is far stiffer along its length than the
  panels it ties, so 25 is enough. It keeps 40 % of the section open instead of 35 %, and takes 0.36 L instead of 0.49 L
  (5 mm of box height instead of 7).

### 4.3 Where the board goes and how it is held

- **One board on all four corner blocks (chosen).** At 250 long it reaches from the front pair of blocks to the back
  pair, so every corner foot lands on a block.
- Keeping the two boards: whichever way they lie, each would have one end over the open floor, 38 mm lower than the
  blocks.
- Feet on the floor between the blocks: that space is only 199 × 222, too small for the parts.

### 4.4 Where Rz goes

- **On the baffle's inner face in the bottom compartment (chosen).** It is the one wall there with room. The board sits
  beside it, not above it, so Rz's heat rises past the board instead of into it.
- The back wall has the binding posts. On a side, the plate would stand at the same height as the board's edge.
- Under the board, or on the board itself, the heat of a 64 W abuse case would rise into PETG.

### 4.5 The feet

- **32 mm in from the front and back faces (chosen).** That is the furthest out they can go with everything under the
  box: the foot's Ø60 top then reaches 2.0 mm from the edge (the check's limit), and the pads 0.75 mm.
- Further out would need an overhang. Not chosen.

## 5. The design

### 5.1 The right side, off until the refit

- **Which side.** The right one. Apart from Rz's plate pilots (dropped, section 5.3), the two sides are identical: same
  cut-out, same radiator, same screw holes.
- **Build.** The box is built as the guide describes now, with the right side screwed in dry for the whole glue-up so
  that everything else is glued square to it. Every face of the right side that meets glue gets packing tape as a
  release film: its four edges, and the spots where the brace ends, the corner blocks and the backing block touch it.
  The right backing block is glued to the baffle and the top only.
- **Corner cuts.** Both are made with the right side still screwed on, so its corner is cut together with the top, the
  baffle and the backing block. Then the side comes off. At the final glue-up the pencil witness lines and the pilots
  put it back in register, and a light sanding blends the cut face.
- **While it is off.** The board goes in through the open side, along with Rz's plate, the wiring, the felt on the right
  side's inner face (glued to the side itself) and any sealing inside.
- **Fit (my call).** The right side is cut exactly like the left one. The packing tape stays on its edges through the
  measuring, so the side goes back snug, and comes off just before the final glue-up. Its thickness, about 0.05 to
  0.1 mm on each face, is then the epoxy's glue line. Cutting the side undersize instead would loosen the seal while
  measuring.
- **Measuring (my call).** The side goes on with its own screws, driven by hand into the dry-fit pilots, and the four
  seams are taped on the outside. It goes on once and stays for the whole session. Screws rather than clamps, because
  screws pull the frame onto the side's edges: the side then behaves like a glued one. Clamps press the side against the
  brace ends but leave its edges loose, so they leak (and leaks shift the radiators' tuning) and let the radiator's wall
  rattle. Clamps plus tape remain possible if the owner prefers them.
  - Swapping drivers works as `docs/measuring.md` says now, through the woofer's cut-out. For that, a temporary pair
    of wires runs from the binding posts up through the braces' wire holes into the top compartment.
  - **Tight enough to measure** (my call; the refit reads the impedance peaks near 19 and 23 Hz, and a leak shifts
    them):
    - first the checks of guide section 8;
    - then an impedance sweep (REW), the side taken off and screwed and taped on again, and a second sweep;
    - the two must agree within 0.5 Hz at both peaks and within 5 % in their height. If they don't, find the leak
      before measuring.
- **Before gluing.** With the board in and wired, screw the side on dry again and check the finished speaker:
  impedance sweep, polarity and a short listen, compared with what the refit predicted. Glue only after that, because
  a wiring fault cannot be reached afterwards.
- **Final glue-up (my call: slow epoxy).** Slow-setting epoxy (30-60 minutes' working time) goes on both mating faces:
  the side's four edges and the frame's faces they meet, and the side's faces at the brace ends, the right corner
  blocks and the right backing block. The screws go back
  into the same pilots, the brace screws included.
  - Why epoxy and not PVA: the side slides in as a plug onto four edges and five other faces at once. PVA's 5-10
    minutes is not enough time, and it fills gaps poorly. Epoxy fills gaps, seals and does not foam into the box, as
    polyurethane glue would.
  - Then the air-tightness check (guide, section 8).
- **Finish.** The finish (fill, sand, seal the edges, prime, paint) moves to after the final glue-up, so the speaker is
  measured in bare MDF. The drivers and the head come off or are masked for painting.
- **Order of the whole build:** panels and dry fit → glue-up with the right side dry → corner cuts → side off → drivers,
  feet, head, temporary post pair → side screwed on and taped → air-tightness check and measuring → refit → buy the
  parts and print the board → side off → board, Rz, wiring, felt → side on dry and electrical check → final glue-up →
  air-tightness check → finish → reassembly → tuning check (guide, section 13).

### 5.2 The crossover on the floor

- **One board** replaces boards W and C: 250 front to back × 210 across, the same area as the two today. Parts face up
  and the solder side faces down.
- **Position.** Centred across (6 mm from each side). Its front edge is 36 mm behind the baffle's inner face (room for
  Rz, section 5.3) and its back edge 33 mm in front of the back's inner face (clear of the post studs, 13 mm plus their
  nuts).
- **Feet.** The existing grommet feet:
  - four over the blocks, inset 10 from the board's corners (centres x ±95, y 46 and 276 from the baffle's inner face),
    screwed into the blocks' tops;
  - two more at mid-length (y 161), standing on the floor, their tubes 38 mm longer. The plate spans about 230 mm
    between the blocks with the iron coils on it, so these two stop it sagging and singing.
- **Heights.** The board's underside is 54.6 above the floor and its top 58.6. The tallest part allowed (70) reaches
  128.6, leaving 60 mm under the lower brace for hands and wires.
- **Layout rules,** in addition to today's (runs kept apart, solder on one side, marks):
  - every coil at least 50 mm from Rz's plate, which means at least 27 mm in from the board's front edge;
  - the iron coils (L1, Lz) next to feet;
  - the input (IN+, IN-) at the back edge facing the posts;
  - the driver outputs at the back edge, middle, where the wires come down.
  The existing router (`box/board_layout.py`) lays out and routes the one board.
- **If the five coils will not fit** (today the two boards stood apart, now all five coils share one plane):
  - first, turn coils so that their axes differ: the rule `COIL_FAR` already allows that, with a 15 mm gap;
  - hard limits: the board's outline, Rz's plate and `COIL_FAR` itself (the coils' coupling);
  - if there is still no clean layout, stop and report to the owner. Do not relax a rule to make it fit.
- **Wires.**
  - Amplifier: one pair from the posts to the board, about 0.2 m (today two pairs of 0.8 and 1.0 m).
  - The woofer's pair and the coax's two flat cords (8 × 4 mm) come down the back wall through a Ø16 hole in each
    brace's back rail (was Ø10, for the post wires going up).
  - Lengths from the model.
- **Wiring sheets:** B10-B12 redrawn for one board.

### 5.3 Rz's plate

- **Place.** On the baffle's inner face in the bottom compartment, centred, 45 to 180 above the floor: clear of the
  front corner blocks below (38) and of the lower brace above (188.5).
- **Plate.** 140 wide × 135 tall × 3 thick (189 cm², 90 % of today's 140 × 150). It stands on four 10 mm spacers on
  pilots in the baffle. The pilots are drilled at the refit, through the plate, while the side is off: the refit may
  change Rz, and the plate's size is checked against the refit's Rz before drilling. Rz sits on its inner face,
  terminals sideways, as today with thermal paste and two M3 screws.
- **Clearance.** Rz's top is 27.8 mm from the baffle; the board's front edge, 8 mm beyond it.
- The right side's four plate pilots (guide 5.2, step 4) are dropped.

### 5.4 The braces' cross

- **Shape.** Each brace is one 19 mm piece, 222 × 319, with four windows of 63.5 × 112 (inside corners R6). That leaves
  bars 25 wide on its centre lines: one front to back in the middle, and one side to side at mid-depth, 159.5 from the
  brace's front edge, in line with the radiators' centres. The outline and the rails are unchanged.
- **Open area:** 40 % of the section (was 53 %). Anything that once went through the single window now goes through a
  quarter: wires and the sealant nozzle.
- **Wire hole:** Ø16, through the back rail on the middle, 17.5 from the back edge, where the front-to-back bar meets
  the rail.
- **Air, and the box's height (my call).**
  - The two crosses take 0.357 L. The single board and the smaller plate take 0.009 L less than the old boards and
    plate. At 771 the net air would be 49.80 L: inside the ±0.3 L band, but only 0.10 L from its edge, and the refit
    may change the parts' volume after the box is built.
  - So the box grows 3 mm, to **774**: net air 50.02 L, centred in the band. The sides, the baffle and the back are
    3 mm longer; the cut list and every drawing's heights change. The feet become 3.8 mm shorter so the tweeter stays
    at 906 (section 5.5).
  - The tuning is unchanged; the radiators' 35 g stays. The builder confirms with the bass model.

### 5.5 Feet

Amended by section 8.2: the bolts 32 mm from the sides, the top face square, the pads 20 mm past the side faces.

- **Position.** Centres 32 mm in from the front face and from the back face (were 52 and 49 in); 51 mm from the sides
  as before. Centre to centre front to back: 296 (was 259). The front feet are 10.34 taller than the back ones (was
  9.04).
- **Tweeter height.** The box is 3 mm taller (section 5.4), and with the back feet 17 mm further back the tilt lifts
  the tweeter another 0.59 mm. To keep it at 906.0, the back feet's `h_back` goes from 29 to 25.17 (stand 26.17) and
  the front feet become 35.51 tall.
- **Bolts** stay at 40 and 50 mm:
  - back bolt's tip 24.1 past the foot (limit 29.3);
  - front bolt's thread 23.7 in the E-nut (20 wanted).
- **Turn-stop pin.** On the back feet it moves to 20 mm in front of the bolt (today it is behind). At 32 from the back
  face, a pin behind the bolt would land under the back panel, outside the block and next to the bottom's screws.
- **Inserts over the blocks:** the E-nuts sit 20 mm (front) and 17 mm (back) from their block's centre (21.5 allowed).
- **The bottom's screws.** Four of the bottom's screws would land under the feet's Ø60 tops: those at 40 and 220 from
  the left edge, 11 from the front edge and 9.5 from the back edge. They move inboard, clear of each foot's top by at
  least 5 mm, and `problems()` gets a check for it.
- This amends the printed-feet spec's section 5.4 ("front to back on the corner blocks' centres").
- **Stability** (my estimate; MDF 720 kg/m³, the crossover's mass guessed at 3 kg):

| | now | after |
|---|---|---|
| centre of gravity above the floor | 568 mm | 510 mm |
| tips forward at | 15.6° (45 N pushed at the head's top) | 17.9° (47 N) |
| tips backward at | 16.0° (46 N) | 20.8° (55 N) |
| tips sideways at | 12.6° (36 N) | 13.9° (36 N) |

  Sideways stays the weakest direction. The lower centre of gravity raises its angle, but the push it takes is set
  only by the pads' reach to the side, which is already at its limit (3.5 mm inside the side face). Only a wider
  footprint (outriggers or a plinth) would change that; section 8 now widens it.

### 5.6 Lining (guide, section 9)

- **Top compartment:** the back (new), both sides in full (no plate any more), the top's inner face.
- **Middle compartment:** the back. The sides stay bare (the radiators).
- **Bottom compartment:**
  - the floor between the blocks, under the board, with holes for the two floor feet;
  - the back and the sides above the board's tallest part (the board is 6 mm from the sides);
  - the baffle stays bare, with Rz's plate on it.
- The right side's felt goes on while the side is off.
- The braces stay bare.

### 5.7 What else follows from it (the builder carries all of it through)

- `box/box_layout.py`: the board, the plate, the braces, the feet, the air ledger, `problems()`. Plus `build_box.py`,
  `box_drawings.py`, the assembly (GLB, STL, report), the renders and `box_report.json`.
- Board: `board_layout.py`, `build_board.py`, `board_wiring.py`, `render_boards.py`, the board STL (one file replacing
  `XB_BoardW` and `XB_BoardC`), drawings B09-B12, board renders.
- Feet: `build_feet.py`, the feet's STLs and drawing, and the amendment to the feet spec (its sections 2 and 5.4).
- Drawings B00-B07: the new height, and wherever they show the boards, the plate pilots, the braces, the bottom's
  screws or the feet's holes.
- `docs/box-build.md`: sections 1 (layout table, air budget), 2 (materials: epoxy, packing tape, the plate, wire), 5
  (machining), 6 (dry fit), 7 (glue-up with the right side dry), 8, 9, 10, 11, 12 and 14.
- `docs/measuring.md`, section 1: what is built, the side screwed on and taped, the temporary post pair.
- `head/README.md`: the coax cords now run to the bottom compartment.
- `README.md`: text and pictures of the inside.
- Tests: `box/tests` (`test_box`, `test_board`, `test_assembly`, `test_feet`). Analysis: no change to the sound model;
  re-run the bass model at the new net air (50.02 L).
- `tasks/todo.md`.

## 6. Left to the builder

- The board's part placement and routing, within the rules of 5.2.
- Wire lengths, from the model.
- The pilots' exact positions (the board's feet in the blocks and on the floor, the plate's in the baffle) and the
  drawings' layout.
- The guide's wording, following the order in 5.1.

## 7. Prior art checked

- **This repository:** the board router and wiring sheets (`box/board_layout.py`, `board_wiring.py`), the box checks
  (`box_layout.problems()`) and the lining practice already in the guide (Gravesen). All reused.
- **Web, mounting the crossover:** diyAudio threads report that crossovers mounted flat on the cabinet floor are common
  and serviceable, with damping material put on top rather than under the board. No measured comparison with a board
  behind the woofer was found.
- **Web, cross bracing:** Audioholics' FEA article on bracing, and diyAudio threads (a cross works only when its bars
  are rigidly joined; a panel's resonance rises with the inverse square of its free size).
- **Web, the last panel:** diyAudio and Stereonet threads (finish all internals, the crossover included, before the
  last panel; epoxy for its working time and gap filling; cleats with a gasket only if the panel must come off again).

## 8. Amendment, 2026-12-26: the feet past the sides, the braces' router guide

Owner, 2026-12-26: "let's move feet to the sides so the feet extend beyond the loudspeaker side edges to increase
stability"; "let's go for four outrigger feet"; on the reach, "let's go for A" (the pedestal widened, its pads 20 mm past
each side face; B, an arm reaching 35 mm, declined). On the braces, after asking for router guides: ""+" is fine".

### 8.1 Why 20 mm

The feet print top face down without supports, so no face may lean flatter than 45 degrees from the bed
(`build_feet.problems()`: 44.5). The top face must stay 2 mm inside the box's edges, and the back feet are 25.17 tall,
so a 45-degree flare can carry the pads' rim only about 25 mm past the top face's edge. Pads ending 20 mm past the side
face leave 0.8 degrees to spare. Found on the way: with the back feet 25.17 tall, the approved round Ø60 top already
sits at 44.5 degrees; the square top below fixes that too.

### 8.2 The feet

This replaces section 5.5's "51 mm from the sides" and the feet spec's sections 5.2 to 5.4 and 5.6 where they differ.

- **Bolts** 32 mm in from the side faces (x +-98; were 51 in, +-79), and still 32 mm in from the front and back faces.
  The E-nuts sit 17 mm across and 20 mm (front) or 17 mm (back) along from their block's centre (21.5 allowed each way).
  The turn-stop pins stay 20 mm from their bolt towards the box's middle, inside the blocks.
- **Top face:** a 60 x 60 square with R6 corners, centred on and square to the bolt (was round, Ø60). Its edges lie
  2.0 mm inside the side face and the front or back face.
- **Pads:** the bean pair's waist 4.5 mm outboard of the bolt. The beans' outer ends are 20 mm past the side face
  (x +-150), their inner ends 75 mm inside it (x +-55). Their ends stand 15.4 mm apart (was 14.5), so the Ø25
  counterbore keeps 1.5 mm of plastic to each pocket at its new place along the beans. The pair is 63.4 deep front to
  back: the pads end 0.3 mm inside the front and back faces, and the foot's rim round them 2.0 mm past (today's design:
  1.5).
- **Body:** the convex hull of the top square and the bottom outline, as before. Flattest face: back feet 45.3
  degrees, front feet 55.1 degrees from flat (44.5 wanted).
- **Unchanged:** heights, bolts, washer, torque, threadlocker, pin, material and print orientation.
- **Four parts:** with the beans outboard, a left foot is the mirror image of a right one: `BX_FootFrontLeft`,
  `BX_FootFrontRight`, `BX_FootBackLeft`, `BX_FootBackRight`, each with its pads for the assembly. Each carries its
  corner's letters (FL, FR, BL, BR) cut 0.6 mm into its top face: hidden once fitted, read while fitting. (Claude's
  call.)
- **Load:** the beans' middle (x +-102.5) stays under the box (the side face is at 130). Standing still, the weight
  sits inside the box's footprint and the bolt carries no bending; the outboard ends take load only as the speaker
  starts to tip.
- **The bottom's screws:** the square tops reach further in both directions. Every bottom screw keeps the approved
  5 mm from every foot's top (heads Ø8). So the front and back rows start 71 mm from the side faces (the approved plan
  had 90), and the side rows' end screws move from 62 to 71 mm from the front face and from 59 to 71 mm from the back
  face. The rows keep their spacing rule (pitch at most 150), which gives two screws in each front and back row and
  three in each side row: 57 screws in the box, as in the approved plan.
- **Stability** (the same estimate as 5.5):

| | approved design | amended |
|---|---|---|
| tips sideways at | 13.9 degrees (36 N pushed at the head's top) | 16.4 degrees (43 N) |
| tips forward at | 17.9 degrees (47 N) | 17.9 degrees (47 N) |
| tips backward at | 20.8 degrees (55 N) | 20.8 degrees (55 N) |

  Sideways is still the weakest direction, by 1.5 degrees instead of 4. The feet's rims make the footprint 304.5 mm
  wide (the box is 260).

### 8.3 The braces' router guide

- **One guide for all eight windows** (two braces, four windows each): `box/print/BX_BraceTemplate.stl`. It is a
  10 mm plate the brace's full size, with a lip 6 mm deep and 4 mm wide round all four edges, 0.5 mm clear of the brace
  each way (the saw's tolerance), and the four windows cut through it at their exact size and place: 63.5 x 112, R6
  corners. Overall 231 x 328: fits the Kobra 3 Max's bed. It prints lip up, without supports.
- A Ø3 hole marks the wire hole's centre on the back rail, and "BACK" is cut into the plate beside it: the wire hole is
  the only thing that makes a brace one way round.
- **For a pattern bit with a top bearing,** 12.7 mm (1/2") or 12 mm, cutting length at least 25 mm (Claude's call: it
  fits any router, while guide bushes differ by make). A 12.7 mm bit leaves R6.35 corners, which is harmless.
- **Method** (guide, section 5.6): trace the windows through the guide; jigsaw 2 to 3 mm inside the lines; put the guide
  back with its lip over the brace's edges; fix it with double-sided tape and two clamps on its ends; rout once round
  each window with the bearing on the guide. Drill the wire hole, Ø16, at the mark.
- Built by `build_guards.py` beside the woofer and radiator templates, and checked like them: a closed mesh, and the
  openings' size and place against `box_layout.brace_windows()`. Listed in the guide's printed parts. (Claude's call.)

### 8.4 What changes beyond the approved plan

- `box_layout.py`: FOOT_FROM_SIDE 32; FEET top_side 60 and top_r 6 in place of top_d; pad_gap_ends 15.4; the pads'
  reach past the side face (20) and the waist offset derived from it; foot_tip_x() and pocket_wall() at the offset;
  the side-face check turned round (the pads reach past, the top face stays 2 mm inside); the bottom screws' clearance
  on all four rows.
- `build_feet.py`: the square top, the offset beans, four mirrored parts with their letters; `test_feet` recalibrated.
- `build_guards.py`: the brace guide, its report entry and test.
- Drawings B03, B03b and B07, the assembly and its renders, `docs/box-build.md` (tools, printed parts, section 5.6, the
  feet's section), the feet spec's amendment note, and `tasks/todo.md`.
- **Prior art checked:** the project's own drilling templates (`BX_WooferTemplate`, `BX_RadiatorTemplate` in
  `build_guards.py`) are the pattern for the guide; routing a window to a template with a top-bearing pattern bit is
  standard practice, and the guide already sends the reader to a jig for the round cut-outs. The outrigger bars of
  commercial floor-standers set the idea, not the form: printed feet on the owner's gel pads stay.
