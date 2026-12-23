# Head revision: feet outside the bubble, a smaller teardrop, a tail to a rounded tip

2026-12-22. Status: **approved by the owner on 2026-12-22, with one change, made here: the tip stays inside the box's
back and is rounded like a ball (section 4). Of three tip shapes the owner chose A, the dome with no ring
(2026-12-22).** Built in the model on 2026-12-22 (plan `../plans/2026-12-22-head-revision.md`, Tasks 1 to 7); the
measured values are in the table in section 1 and in "Left to the builder". Nothing is printed yet.
Supersedes, in `2026-12-18-closed-head-design.md`: section 6 (studs and nut pockets), 8 and 9 (the rear joint and
the tail), 10 (where the cables leave), 14 (volume and mass) and the bubble's size. Everything else in that document
stands.

This speaker is a passive 3-way: a sealed printed head for the SICA 5.5 coax (the flower, with its bubble behind it)
on an MDF woofer box tuned with two side-firing passive radiators.

Drawings, next to this file (made by `head/analysis/revision_2026_12_22.py` from the build's own shape functions; its
numbers are in `head/analysis/revision_2026_12_22.json`). They show the proposal the owner approved on 2026-12-22, not the
model as built: where the build differs, the build supersedes them (for example the box-top cable holes, drawn at Y 125,
are at Y 135 as built; the socket, drawn 22 mm long on a 4 mm spigot with the screws square to the axis, is 28 mm long on
a 6 mm spigot with the screws square to the surface). The model as built is in `head/renders/` and
`head/closed_head_report.json`:
- `2026-12-22-head-revision-side.png`: side view, today in grey, the proposal in blue, on the box;
- `2026-12-22-head-revision-plan.png`: looking down on the box top, the head cut at the spanner's height, the base
  plate, the four feet, the spanner's swing, the pads and the cable holes;
- `2026-12-22-head-revision-details.png`: a front foot cut across, and the seam cut along the axis.

## In short

- **Four feet outside the bubble, on a flat 8 mm base plate** that is part of the head. Each nut sits on top of the
  plate, in the open. A 10 mm open-end spanner reaches it from the box's side and swings ±20°. As built in a 260 box,
  that is 5 mm clear of everything at the front feet and 6.2 mm at the rear with the cables in place (27.5 mm to the
  head alone; the proposal said 28 mm, measured without the cables).
- **The bubble is today's shape at 0.75 scale.** The belly becomes 251 mm across instead of 330, so it fits inside the
  box's 260 mm width. Net air drops from 14.1 L to 5.9 L. The coax's roll-off moves from 73 to 86 Hz (Qtc 0.36 → 0.43),
  still well over an octave below the 220 Hz crossover.
- **A scoop in the bubble's lower side at each front foot,** up to 20 mm deep, gives the spanner's head room (owner,
  2026-12-22). Together the two scoops take 0.04 L of air.
- **The tail carries on the bubble's own taper (28.5°) and ends in a rounded tip,** the end of a Ø40 ball (owner,
  2026-12-22), 14 mm short of the box's back. There is no step and no bolt ring. Head and tail meet at a flush seam
  at Y 110. The tail's spigot carries an O-ring into a short socket in the head, and four flush M4
  screws hold it.
- **Unchanged:** the flower and its petals, the waveguide, the seat, the ring, the protector, the time alignment
  (2.8 mm), the box and where the head sits on it, the front contact face with its two baffle pads, and the two front
  top pads.

## Why

Owner, 2026-12-19: "Bubble bolt slots were meant to show up externally, not inside the bubble. [...] Bubble rear cap
must follow the bubble shape to a close, today it doesn't. Bubble size can decrease aprox proportionately as we don't
need so much internal volume for the Sica driver (this: to accommodate for the external bolting feet."

Owner, 2026-12-22: "bring a proposal with feet that are reachable with a spanner"; "I can accept front protrusions
towards the bubble inner side to accommodate for external bolting space".

Owner, 2026-12-22, approving the proposal: "yes but only one adjustment: modify draft design so bubble's rear tip
doeasn't extend beyond box rear end. You can round the rear tip with something like an almost half of a ping pong ball
shape."

## Goals

1. The four bolting feet stand outside the shell, where their slots and nuts show, and a spanner reaches every nut
   and has room to swing.
2. The bubble is smaller, with the same shape scaled down.
3. The tail continues the bubble's curve to a close, rounded at the tip, and stays inside the box's back.
4. The flower, the time alignment to the woofer and the box stay as decided.
5. The head still prints nose up, with no supports inside the bubble; the bubble stays airtight.

## Not goals

- The response mismatch (correction 2 of 2026-12-19) is investigated separately.
- Refitting the crossover (Claude's call, after the builder check). The rebuild writes the new volume into the head's
  report; the system model reads it from there, and its two tests that pin 14.14 L (`analysis/tests/test_system.py`,
  `head/tests/test_report.py`) move to the new value. The crossover's part values stay: the new volume moves the mid's
  level at 220 Hz by about 0.2 dB (sealed-box estimate), and correction 2's investigation reviews the same model, so
  the refit waits for it. The rebuild reports the modelled change at 220 Hz.
- The box's size and its radiators.

## What would make it a failure even if it prints

- The waveguide surface, the petals' outline or the seat changes.
- A nut ends up hidden again, or a spanner cannot turn it.
- Anything pierces the sealed air.
- The tip sticks out past the box's back.
- A support is needed inside the bubble.
- The head touches the MDF anywhere other than through its pads.

## Approaches

### How the feet get room for a spanner

At the spanner's height (14 to 20 mm above the box top), today's head covers the box top from the baffle back to the
bubble, and the bubble then covers it out to the box's sides. There is no free spot for a nut (plan drawing, grey
line). The front feet are the hard part. In front of them are the supports behind the lower petals, which reach back
to about Y −10 at the box top. Beside them is the bubble's belly.

1. **Shrink the bubble to 0.68,** where all four feet fit with no dent. Measured on the section, this needs the front
   feet at Y 6 or further back. It works, but the bubble shrinks further than the feet need (4.3 L net).
2. **Shrink to 0.75 and scoop the bubble's lower side at the two front feet (chosen;** the owner accepts the dents,
   2026-12-22). This is the largest scale at which the belly still fits inside the box's width. The scoops are
   small: 0.04 L.
3. **Keep today's bubble and open spanner bays into the flower's back.** Rejected: the bays would run 50 to 80 mm deep
   through the lower petals' supports (today's tunnels made wider). The nuts would still sit inside the head.
4. **Put all four feet behind the belly** (at 0.75, from Y 48 back). Rejected: the head would be held only at its back,
   with its centre of gravity (about Y −37) 85 mm ahead of the nearest stud.

### The joint at the seam

1. **A spigot on the tail with an O-ring, a round socket in the head, and four flush screws across the seam
   (chosen).** The outside runs on unbroken. The O-ring seals without liquid gasket and can be reused, and the screws
   set the tail's angle, so the ornament stripe lines up. This is the usual end cap for round sealed housings (a radial
   O-ring seal).
2. **Today's face joint,** a flange with axial bolts and liquid gasket. Rejected: its Ø228 bolt ring stands proud of
   the outline, and the bolts need a key from behind, which a tail that tapers to its tip does not leave room for.
3. **A screw-on tail or a bayonet.** Rejected: tool-free, but neither stops reliably at a set angle (the stripe), and
   both can work loose.

### Where the seam goes

**At Y 110, behind the rear feet (chosen).** The head keeps all four feet, the tail comes off without touching them,
and the opening is 141 mm across for the wool and the wiring. At Y 120 the opening would shrink to 130 mm. Further
forward, the rear feet would land on the tail.

## The design

### 1. The bubble

- **Shape:** today's inner profile (`BULB`) up to its knot at Y 144.6. From there it runs straight on with its own
  slope (−0.542, 28.5° off the axis) to its end: the teardrop, rounded at the tip (section 4). The whole profile is scaled by 0.75 about the bulb's start
  (Y −87.5, on the axis).
- **Around the driver** the air keeps a radius of at least 75 mm back to the motor's rear face (Y −41). That leaves 13
  mm or more around the basket and 24 mm around the motor. Scaled alone, the bubble would leave only 3 to 9 mm around
  the basket. This part lies inside the flower's back, out of sight.
- **Wall and floor as today:** a 6 mm wall square to the surface, and a flat inner floor 87.5 mm below the axis.
- **The flower's back follows** with no change to the flower's front:
  - the support under each petal keeps its surface and slides its foot along its own 45° line onto the smaller bulb,
    from (Y −14.1, r 125.9) to (Y −12.0, r 123.8);
  - the 45° cone behind the waist now meets the bubble about 10 mm further back (about Y −50).
- **The padding cage, its hooks and the wool holders** scale with the bubble. As the owner ruled, they change shape
  and nothing is left out. The cage's ribs end at the seam plane: from the hub they run 45° back to a foot on the
  print bed inside the socket opening (r ≤ 60, inside the spigot's bore), and from the wall a 45° edge brings them back
  to that leg (Claude's call, 2026-12-22: the ribs are the hub's only support in the nose-up print).

| | Today | Proposal | Measured on the model (Task 6) |
|---|---|---|---|
| Belly, outside | Ø330 | Ø251, at Y 0 | |
| Back end | tail tip at Y 330, behind a Ø228 bolt ring | a rounded tip (a Ø40 ball's end) at Y 231, 14 mm inside the box's back; no ring | |
| Air above the floor | 13.2 L (head) + 1.3 L (tail) | 6.52 L | 6.57 L: 5.55 L (head, to the socket's front face) + 1.02 L (tail) |
| Net air (less the driver, 0.40 L; cage and holders, 0.14 L; scoops, 0.04 L) | 14.1 L | 5.9 L | **6.00 L** (5.995): the head's air 5.39 L (less the cage, holders and scoops' walls, 0.16 L) + the tail's 1.01 L (less its four insert bosses, 7 cm³, and the ribs' legs, 8 cm³) − the driver 0.40 L. The leak test's flood counts 6.41 L of air in 1 mm cubes: 6.01 L net |
| SICA 5.5 in it (Vas 5.4 L, Qts 0.31, Fs 62 Hz) | Qtc 0.36, roll-off 73 Hz | Qtc 0.43, roll-off 86 Hz | Qtc 0.427, roll-off 85.5 Hz |
| The head's mass, with the driver, ring, tail, wool and hardware | 7.67 kg | about 6.4 kg | **6.68 kg** (6.6848) |
| Its centre of gravity | Y −9 | about Y −37 | **Y −49.4**, between the front top pads (Y −95.3) and the rear feet's pads (Y 60); the hardware counted at its parts' places (the eight pads' centre Y −45.5, the four stud sets' Y 45) |
| The mid's level at 220 Hz, on axis (system model; the crossover not refitted) | | about +0.2 dB (sealed-box estimate) | **+0.24 dB** (14.138 L → 5.995 L) |

The bubble's shell goes from 2 560 cm² in the head (1.95 kg at Y 62), plus the 0.50 kg tail, to 1 610 cm² with its
tail (1.23 kg at Y 57). The head goes from 7.67 kg to about 6.4 kg, and its centre of gravity moves from Y −9 to about
Y −37, still between the front top pads (Y −96) and the front feet (Y 0). These are estimates from the shell's area
with a 6 mm wall, without the plate, the scoops or the socket; the build recomputes them from the model.

### 2. The base plate and the four feet

- **The plate** is 8 mm thick, following the owner's "8 mm on the feet that hold bolts". It sits 1.5 mm off the box top,
  like today's floor. It runs from the front contact face (Y −117.5) back to the seam (Y 110), X ±118, with 12 mm
  corner rounds. Under the bubble's air it is the bubble's 6 mm floor; elsewhere it is 8 mm.
- **Studs** at X ±100 (30 mm from the box's sides, today's rule), Y 0 for the front pair and Y 90 for the rear pair.
  In box terms, 115 mm and 205 mm behind the baffle face.
- **The hardware is today's:** an M6 insert and stud, an 8 × 16 mm slot along Y, then a rubber washer (Ø20 × 3), a steel
  washer and an M6 nut on top of the plate, in the open.
- **The tool:** a 10 mm open-end spanner, coming in from the box's side. A 15° head turns a hex nut with flips in 30° of
  swing, and the room is checked for ±20°. On the model's section at the spanner's height, the gap is 5.0 mm all round
  the spanner's head at the front feet and, as built in a 260 box, 6.2 mm at the rear with the cables in place (27.5 mm
  to the head alone).
- **Seen from straight above,** the rear nuts show. The front nuts sit under the belly's overhang, about 75 mm above them, and
  show from the side. A socket wrench from above cannot reach the front nuts; the side spanner, checked above, turns all
  four.
- **Pads:** the two front top pads (X ±70, Y −96) and the two baffle pads stay. Each foot gets one pad, 30 mm ahead of
  its slot, clear of the slot, the nut and the cable hole. That makes 8 pads; today has 6. The two rear top pads
  (X ±70, Y 85) move into the feet.
- **Printing:** with the head nose up, the plate stands upright with its rear end on the bed at the seam, as today's
  floor does. Nothing needs support.

### 3. The scoops at the front feet (owner, 2026-12-22)

- **Shape:** around each front stud the bubble's side is pushed in to X ±83, over Y −17 to +17, up to 24 mm above the
  box top. Above that, a 45° roof brings it back to the bubble's side at about 61 mm above the box top. Along Y, its
  ends are 45°.
- **Depth:** 20 mm at its deepest, at the floor (front-foot section in the details drawing).
- **Why 45° everywhere:** the nose-up print then needs nothing inside the bubble. The wall stays 6 mm. The two scoops
  take 0.04 L of air.

### 4. The tail and the seam

- **The seam** lies square to the axis at Y 110. The outside is Ø155 there, and the opening Ø141.
- **The tail** carries the teardrop from the seam to its tip at Y 231, with a 6 mm wall. It prints tip up, standing on
  its spigot, 149 mm tall; its seam face overhangs the spigot by about 7 mm, 28 mm above the bed, and prints on
  supports outside the part (Claude's call; allowed outside the sealed air), and the seam test ring shows whether the
  face comes out clean. Inside it leans 28.5° (45° at most) and ends in a 45° point. The ornament stripe continues
  across the seam.
- **The tip** (owner, 2026-12-22: it must not pass the box's back, and is rounded like part of a table-tennis ball):
  - Outside, the taper ends on a Ø40 ball, a table-tennis ball's size. The ball meets the taper without an edge, the
    way nose cones are rounded (a spherically blunted cone).
  - Because the taper runs at 28.5°, the dome that shows is 35 mm across where it meets the taper and 10.5 mm tall:
    the ball's last quarter, not quite a half.
  - **Chosen by the owner, 2026-12-22: A** (drawing `2026-12-22-head-revision-tip-options.png`). Considered and not
    chosen, each with a ring where the ball meets the taper: B, almost half a ball (a 13° ring, dome 14.8 mm tall, tip
    at Y 232); C, a full half ball (a 28° ring, dome 20 mm tall, tip at Y 236).
  - Inside, the air ends in a 45° point 6 mm short of the outside's end, so the tail still prints tip up without
    support. The tip is solid there, its wall 6 to 10 mm.
  - The rounding pulls the tip back 22 mm, to Y 231: 14 mm short of the box's back (Y 245 for D 360). A finished box
    up to 14 mm shallower still covers it.
- **The joint:**
  - The tail's spigot (6 mm wall, see "Left to the builder"; 28 mm long) slides into a round socket in the head, from
    Y 82 to the seam (Claude's call, 2026-12-22: a screw square to the 28.5° surface runs forward under a groove at
    Y 90–94; 4 mm more socket kept the O-ring on the spigot with 3.9 mm of plastic to the insert hole. The owner's 4 mm
    O-ring then took 2 mm more, with its groove at Y 84.0–89.4). The head widens going forward from the seam, so the
    socket is filled out to the head's wall; its front face looks up in the print. The socket's mouth has a 15° lead-in
    chamfer, 1.3 mm deep and 4.85 mm long, so the O-ring is not pinched on its way in.
  - An O-ring in a groove on the spigot's outside seals against the socket.
  - Four M4 countersunk screws go through the head's wall into inserts in bosses on the spigot, each square to the
    surface where it sits (Claude's call: the wall there slopes 28.5°, so a screw square to the axis would leave its
    head about 5 mm proud on one side). They sit away from the ornament stripe. They show, flush. Where each clearance
    hole breaks into the socket's bore its edge is relieved, 45° to the bore and at least 0.5 mm deep, so the O-ring is
    not nicked as it slides over the opening (ruling T3-c10).
  - Six since 2026-12-23: two more at ±72° from straight down hold the seam's bottom (owner: "decision: two more screws
    low on the flanks"; `2026-12-23-rear-cap-lower-screws-design.md`).

### 5. Cables

Owner, 2026-12-22, during planning: "the cable hole for the bubble should be the similar (maybe now at an angle) to the
one present in the original file from the other loudspeaker design", with a sketch on the side view: a tilted block on
the bubble's lower flank just ahead of the seam.

- **TL v2's cable pipe, adapted** (`build_tl_v2.py`, `cable_pipe`, `cable_boss`, `cable_bores`): one per cable, one
  on each lower flank, 55° either side of straight down. Each is a block (boss) standing out of the bubble's surface
  with one oval pipe through it and through the wall into the bubble's air. TL v2's sizes: the bore 8.7 × 4.7 mm
  (14 AWG zip cord, 4.0 mm per conductor, 0.35 mm clearance; measure the cable first), 2.5 mm of plastic round it.
  The bore's long side lies in the plane through the bubble's axis, as TL v2's lay along Y.
- **At an angle** (Claude's reading of the sketch): the pipe's axis leans 45° from the bubble's axis, in the plane
  through the axis, pointing out, down and back. Its mouth (the boss's end face, square to the pipe) faces the box
  top behind the base plate; its inner end opens into the bubble's air just ahead of the socket's front face (Y 82).
  The boss stands about 15 mm out of the surface, so the pipe is about 20 mm long, as TL v2's sealed length was.
  Printed nose up, the pipe and the boss's faces lean 45° at most: no support.
- **Where along Y:** the boss's foot is centred on the surface at about Y 95, as far back as keeps 2.5 mm of plastic
  between the bore and the socket, and 3 mm from the seam screws, the wool holders and the cage. The build finds it.
  As built (Task 5): the foot at Y 80. At Y 80.5 the bore would come 2.26 mm from the socket's front face (Y 82).
  With the box-top holes at Y 135 (below), each cable's route clears the base plate's rear top edge by 4.0 mm, measured
  as the flat 8 × 4 mm cord at its widest way round (4 mm either side of its centre line), so the cord clears it
  whichever way it lies.
- **The route:** each cable leaves its mouth heading down and back, passes behind the base plate's rear edge and drops
  into its box-top hole at X = ±(rear stud X − 20), Y 135: (±80, 135) in a 260 box, (±77, 135) at 254, (±100, 135)
  at 300. *Claude's call (Task 7, ruling T7-q1b; the owner's sketch had X ±80, Y 125):* at Y 125 a 250 box left the
  rear spanner only 4.48 mm with the cable in place; at Y 135 every width then kept 5.9 mm or more there and the cable
  cleared the plate's edge by 5.5 mm. Both were measured with a 5 mm round cable; with the 8 × 4 cord's half-width
  (final review) a 260 box keeps 6.2 mm and 4.0 mm, and the narrowest box is 254 mm (see "Left to the builder"). No hole
  in the plate. About 57 mm of each cable's route runs between the pipe's
  mouth and the box top. The seals are as before: butyl putty in the pipe, and a grommet with silicone in each box-top hole.
- **In box terms,** the two box-top cable holes sit 250.3 mm behind the baffle face, 20 mm inside the rear studs: 80 mm
  either side of the centre in a 260 box (77 at 254, 100 at 300).

### 6. What goes

- The nut tunnels, and the pocket bosses inside the bubble.
- The rear joint's collar (R114), its 9 M5 bolts, the nut slots and the gasket groove, and the tail's flange.
- The rear top pads, which become foot pads.

## What changes for the box

- Inserts at 115 mm and 205 mm behind the baffle face, 30 mm in from each side, in place of today's four positions.
- Cable holes at 250.3 mm behind the baffle face, 20 mm inside the rear studs (80 mm either side of the centre in a
  260 box; two, one per cable, as before).
- The drilling guide is remade for the new holes.
- The box must be at least 254 mm wide (final review: the belly, and the rear spanner's room with the cables; see
  "Left to the builder"). The planned 260 is unchanged.
- Nothing else changes.

## Checks before the model counts as done (added to the list in the 2026-12-18 design)

1. Spanner room, measured on the built mesh: at least 5 mm round the spanner's head over ±20° at each foot, in the band
   it moves in, with the cables in place (planned: at the rear feet the cable at X ±75, Y 78 is the nearest, about 12
   mm). As built in a 260 box, the cable is the nearest at the rear feet: the spanner's point nearest it is at (±90,
   96.5), in the band's top plane, 6.24 mm from the cord (`feet[].spanner_gap_cable_at`). So 5.0 mm at the front feet
   (to the scoop's face) and 6.2 mm at the rear with the cables in place (27.5 mm to the head itself); at 254 wide 5.0
   and 5.1, at 300 wide 7.8 and 17.8. The cables are measured as the 8 × 4 cord at its widest way round.
2. Scoops and socket: nothing inside the bubble overhangs more than 45°; the wall is at least 6 mm.
3. Driver: at least 13 mm round the basket and 20 mm round the motor.
4. Seam: the outside steps by at most 0.2 mm across it; the O-ring's squeeze is within the gland range of the O-ring
   chosen; a seam ring is printed as a test piece before the tail.
5. Recomputed from the model: net air with Qtc and roll-off, mass, and centre of gravity inside the pads' and feet's
   pattern.
6. The tip: the outside stays inside the box's back, checked against the finished box's measured depth.
7. As before: closed meshes, the waveguide unchanged against `es_profile`, the leak test, the woofer's frame clearance,
   the print check.

## Left to the builder

- The plate's exact outline, and how it blends into the flower's back and the bubble.
- The pads' exact places, within the rules above.
- How the cage is reshaped.
- How the scoop blends into the bubble.
- The O-ring's size and its gland. Chosen (Task 3): the owner's supplier ring, OD 140 / ID 132 / cross-section 4.0
  (2026-12-22; 132 × 4 is not in Trelleborg's preferred table, Table 45), in a groove on the spigot from Y 84.0 to
  89.4: bottom Ø134.92, 5.40 wide, 3.10 deep against the drawn bore. Squeeze 17.5–27.5 % and fill 0.71–0.80 with the
  bore 0.2 mm large or small in radius; stretch 2.2 %. Worst cases, with the bore ±0.2 in radius, the cross-section
  ±0.10 and the stretch thinning the ring: squeeze 13.8–27.9 %, fill 81.2 % at most. The socket's 15° lead-in is
  1.3 mm deep and 4.85 mm long. Sources: ERIKS O-Ring Technical Manual, Table 3.C-2 (printed p.111: cs 4.0, depth
  3.20, width 5.40, R 0.5), and Trelleborg's O-ring catalog (2024): Table 23 (pp.59–60: cs 4.00 static, depth 3.10,
  width 5.20 +0.25), B.2.3 (stretch 2–8 %), B.2.4 and Fig. 18 (radial static squeeze 10–35 %), B.2.5 (fill 85 % at
  most), Table 15 (lead-in 15–20°, 4.5 mm or more at 15°), Table 26 (cs tolerance ±0.10). The links are in
  `layout.ORING`. Parker ORD 5700 refused the download (403) and was not used. The extrusion gaps those tables give
  apply under pressure; this seal sees only acoustic pressure, so the 0.2 mm radial clearance is no concern.
- Assembly: grease the O-ring and the socket bore lightly (silicone grease), then slide the tail on straight.
- Drive each seam insert at least 1.8 mm below the centre of its hole's mouth; flush would stand proud on the front side
  and stop the tail sliding in. (Measured, Task 4: an insert flush with the mouth's centre stands 1.63–1.66 mm proud on
  its front side, the hole leaning 28.5° to the spigot's surface; the socket leaves 0.2 mm.)
  - The seam screw must then be about 2 mm longer than for a flush insert, to keep its thread engagement. On the model
    (Task 6) the screw runs 11.5 mm along its axis from the top of its head to the spigot's outside (the head's wall and
    the 0.2 mm gap); with the insert sunk 1.8 mm its thread starts about 13.3 mm below the head's top. An M4 × 20 then
    engages 6.7 mm and ends 5.5 mm short of the hole's end; choose the length for the insert bought (13.3 mm plus its
    length, at most 25.5).
- The spigot is 6 mm thick, not 4: the groove takes 3.10 mm and 3 mm of plastic must stay under it (3.10 mm at the
  plain spigot).
- The screws' angles. Chosen (Task 3): ±117.5° and ±150° from straight down, at Y 104. At ±100 (the plan's) the
  bosses inside the spigot would pass 0.8 mm from the ribs' legs as the tail slides on; ±117.5° is the nearest to 100°
  that keeps 2 mm, 62.5° from the cable pipes and 32.5° from the screws at ±150°.
- The cable bores' exact place.
- *Claude's call (final review, I2):* the build refuses a box narrower than the bubble's belly. `layout.box_width_problems`
  checks twice the largest `bubble.outer_r` (Ø250.73 at Y 0.3) against the width, with no margin, because the owner
  measures the finished box and the build takes that width. Why: the owner's rule that nothing on the head stands past
  the box's sides; at 250 the belly stood 0.37 mm past each side and nothing caught it.
- *Claude's call (final review, I3):* the cables' route in the spanner and clearance checks is the flat cord at its widest
  way round, radius (`CABLE_PITCH` + `CABLE_LOBE_D`) / 2 = 4.0, in place of a 5 mm round cable. Why: the bores are sized
  for the 8 × 4 cord, and `CH_CABLE_LOBE_D` now moves the bore and the route together. In a 260 box the rear spanner room
  becomes 6.24 mm (7.74 before) and the route clears the plate by 4.03 mm (5.53 before).
- *Claude's call (final review):* the narrowest box is 254 mm, with the cable-hole rule unchanged (X = rear stud X − 20,
  Y 135). Why: at 251 to 253 mm the rear spanner has under 5 mm to the cord (4.57 to 4.93 by the pre-check calibrated on
  the build), and up to 250.7 the belly stands past the sides; 254 builds with 5.1 mm. The README's drill table lists
  254, 260 and 300.

## Claude's calls (for the owner to check)

1. **Scale 0.75:** the largest at which the belly stays inside the box's width. With the scoops, the front feet fit.
2. **One base plate** for the four feet, not four separate ears. It is stiffer, carries the pads, and prints like
   today's floor.
3. **Studs at X ±100, Y 0 and Y 90.**
4. **Eight pads:** one under each foot, plus the four front ones kept.
5. **The seam joint:** spigot, O-ring and four flush radial screws. The screws show. That is your call, as every
   fastener's look is.
6. **The seam at Y 110.**
7. **The driver keeps r 75 of air** round it to the motor's back.
8. **The tip:** settled by the owner (A, 2026-12-22): a Ø40 ball's end, meeting the taper without an edge, ending
   14 mm inside the box's back.
9. **The crossover is not refitted in this rebuild;** the refit waits for the response-mismatch investigation (see
   Not goals).
10. **The seam screws sit square to the surface, and the tail's seam face prints on outside supports.**
11. **The box-top cable holes follow the width** (Task 7): X = ±(rear stud X − 20), Y 135, in place of the sketch's
    (±80, 125). At Y 125 a 250 box left the rear spanner 4.48 mm with the cable in place; at 135 every width kept 5.9
    or more, and the cable cleared the plate's rear edge by 5.5 mm (both with a 5 mm round cable; with the 8 × 4 cord,
    6.2 and 4.0 in a 260 box, and the narrowest box is 254: "Left to the builder").

## Prior art checked

- **The build's own shape functions** (`build_closed_head.py`): reused for every number and drawing here. The script
  runs them outside Blender, and its section at nut height matches slices of `print/CH_Head.stl` to within about 1 mm.
- **trimesh / shapely for the sections:** trimesh is not installed; a few lines of numpy on the build's functions did
  the job.
- **Named from general practice and not yet looked up** (to be fetched when the build sizes them):
  - DIN 3110 open-end spanner sizes, and the 15° head that turns a hex nut in 30° of swing. The model takes a 10 mm
    spanner with a head 24 mm across (radius 12) and an 11 mm handle (`layout.SPANNER`). The front feet's room is
    exactly 5.0 mm by construction, so the owner measures his spanner's head across the jaws and its handle before
    printing; a bigger head needs the scoops redone (set `SPANNER`, rebuild), and `CH_FootTest` tries it (README,
    "Before printing");
  - radial O-ring glands (the Parker O-Ring Handbook's tables) and radial-seal end caps on round sealed housings;
  - for the tip, the spherically blunted cone of nose-cone design (a sphere tangent to the cone, which sets the tip
    back by R(1/sin α − 1)): chosen, as the standard way to round a cone's end without an edge.
