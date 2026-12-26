# Printed feet on gel pads: design

Status: approved by the owner 2026-12-25 ("yes"), after the builder check's revision the same day. Replaces the
Preffair SP1500 spike cones (owner's choice of 2026-12-24) everywhere they appear.

Amended 2026-12-26 by the crossover-on-the-floor design
(`docs/superpowers/specs/2026-12-26-crossover-on-the-floor-design.md`, sections 5.5 and 8.2; owner: "four outrigger
feet", "let's go for A"): the feet 32 mm in from every face, a square top, the beans 20 mm past the side faces, four
parts (a left foot is the mirror image of a right one) with their corner's letters, new heights, and the back feet's pin
in front of the bolt. The notes in sections 2, 5.2 to 5.6 give the new figures; where the older text differs, the notes
win. The builder is `box/build_feet.py`; its report, `box/feet_report.json`, carries the figures as built.

## 1. Intent

Owner, 2026-12-25: "design 3d printed loudspeaker feet that go screwed to the bottom with an M8 with metal thread
insertions into the mdf. The feet bottom to be designed to rest on two quarter moon gel pads that I sent you. In other
words: weight forces to be transmitted from a circular base to two quarter moon shapes per foot with an M8 with washer
going upwards through its middle." Then: "quarter moon = bean"; "Feet need to be built appropriate for the loudspeaker
weight. They can be placed longitudinally or sideways as you deem fit"; and, of the two shapes offered, "pedestal".

The speaker stands on gel, not on spikes: the gel pads are the only contact with the floor. A printed foot carries the
weight from the box's bottom down to the pads, and an M8 bolt from below holds the foot to the box.

## 2. Goals, non-goals, anti-goals

Goals:
- Four printed feet, each standing on two of the owner's bean gel pads, held by one M8 bolt with a washer that goes up
  through the foot's middle into a metal insert in the MDF.
- Strong enough for the speaker's weight with a wide margin, and staying tight for years (printed plastic under a bolt
  slowly gives way: the design keeps the pressure under the washer low).
- The 2 degree backward tilt (owner, 2026-12-24) and the tweeter at 906 mm above the floor (owner, 2026-12-24) kept.
- The box as designed: 771 mm tall, 50.15 L of air (the owner's 50 L, `box_layout.problems()`: 50.0 +- 0.3). The box's
  height was worked out for feet 30 mm tall; the feet are made that tall, so nothing in the box or the sound changes,
  and the height is final (it had been waiting for a measurement of the cones).

Amended 2026-12-26 (crossover-on-the-floor design, 5.5 and 8.2): four printed feet as four parts, `BX_FootFrontLeft`,
`BX_FootFrontRight`, `BX_FootBackLeft` and `BX_FootBackRight`, a left foot the mirror image of a right one. The box is
now 774 mm tall with 50.02 L of air (that design's section 5.4); the back feet are 25.17 mm tall (the box's underside
26.17 above the floor with a pad's 1 mm out) and the front ones 35.51, which keep the tweeter at 906.0. Each foot's
pads reach 20 mm past the box's side face, so the speaker tips sideways less easily than on the cones (5.6).

Non-goals:
- Tuning the gel's isolation (its stiffness is not known; section 9).
- Adjustable height. The feet are fixed; the tilt is built in.

Anti-goals (a failure even if it works):
- Anything other than the gel touching the floor: the bolt head, the washer or the plastic.
- A foot that can turn on its bolt: the tilt is built into the foot's top face, so a turned foot leans the speaker the
  wrong way.
- A speaker that tips over more easily than on the cones.

## 3. Constraints

- **Inserts:** the zinc M8 E-nuts 20 long already chosen (`box_layout.FEET`: Ø11 holes 20 deep, set flush; past each a
  Ø9 bore to 32 mm deep from the bottom face), in the box's 19 mm bottom over the two glued 19 mm 60 x 60 MDF squares in
  each inner corner (owner, 2026-12-23 and 2026-12-24). The box is not built yet, so the holes can move.
- **Gel pads:** the owner's bean pads (the head uses one; caliper photos 2026-12-24): 95 long, 24 wide at the ends, 17 at
  the waist, 2 mm thick, one long side straight (`head/layout.py`: `BEAN_L`, `BEAN_W`, `BEAN_WAIST`, `PAD_T`,
  `bean_outline()`, area 1907.9 mm2). Pockets as the head's: the outline plus 0.25 mm (`PAD_CLEAR`), 1 mm deep
  (`PAD_POCKET`), so a pad stands 1 mm out (but see section 9).
- **Box:** 260 wide x 360 deep x 771 tall outside, 19 mm walls, 22 mm baffle; corner blocks centred at x +-81 and
  y -64.52 (front) and 194.48 (back), head coordinates (x across, y back from the box front at y -116.52, mm).
- **Tilt:** 2 degrees backward; **tweeter:** 906 mm above the floor (`box_layout.TWEETER_ABOVE_FLOOR`,
  `tweeter_above_floor()`).
- **Material:** PETG, as the head.

## 4. Approaches

Both carry the same pads, bolt and tilt; they differ in shape.

- **A. Puck:** a round disc about 110 mm across, the pads set into its underside. Simplest and stiffest; the most direct
  reading of "a circular base on two quarter moons".
- **B. Pedestal (the owner's choice):** a round top 60 mm across against the box, the size of the corner block above it,
  flaring down to the pads' oblong. Lighter to look at, about half the plastic, the same strength for this load.

The owner picked B.

## 5. The design

### 5.1 Load and strength

The speaker weighs about 28 kg (estimate: MDF 15.1 kg net of the braces' windows and the drivers' cut-outs at
735 kg/m3; head, ring, tail and coax 6.17 kg as `head/closed_head_report.json` gives them; woofer about 3, radiators about
1.2, crossover about 1.8, wool, wiring and glue about 1). Its centre of gravity is about 556 mm above the floor and,
tilted, about y 54: the front feet carry about 74 N each, the back feet about 63 N. The pads see about 20 kPa.

The feet are sized for four times the static load (about 300 N a foot: an uneven floor, the speaker walked on two feet
while moved, a knock). At its narrowest, the Ø60 top less the bolt hole, a foot has about 2,760 mm2 of plastic: 0.11 MPa
at 300 N, against tens of MPa for PETG. Weight is not what limits the foot.

What limits it is the bolt. A bolt squeezes the plastic under its washer, and printed plastic under a constant squeeze
slowly gives way, which loosens the bolt. The weight itself presses each foot onto the box; the bolt only has to hold the
foot on when the speaker is lifted, and the pin (5.3) keeps it from turning. So the bolt is tightened lightly:
- **a large washer**, DIN 9021 M8 (Ø24 x 2): about 390 mm2 on the plastic, against 137 for an ordinary M8 washer;
- **by torque only: 1.5 Nm**, with a torque screwdriver and a 6 mm hex bit, and medium-strength threadlocker on the
  bolt so it stays put without force. That is about 0.9 to 1.25 kN of squeeze (T = K F d, K 0.15 to 0.2 with
  threadlocker), 2.4 to 3.2 MPa under the washer, and a light pull on the zinc E-nut, which `docs/box-build.md` warns not
  to pull hard;
- **solid plastic round the bolt**: the slicer prints a cylinder Ø29 round the bolt's axis (the counterbore's Ø25 plus
  2 mm) solid (100 %) through the foot's whole height, so all of the washer bears on solid plastic.

### 5.2 The pads and their pockets

Two beans per foot, their long axes across the box (x), their hollow sides facing each other. Their ends stand 14.5 mm
apart, so the gap between them is 28.5 mm at their waists: the bolt's Ø25 counterbore (5.3) sits there with 1.5 mm of
plastic between it and each pocket (and more everywhere else round it). The two beans make an oblong 95 x 62.5. Each
sits in a pocket of its outline plus 0.25 mm, 1 mm deep (section 9 may make it 0.5).

The pads and the counterbore are centred on the point where the bolt's axis meets the bottom face, not under the E-nut:
the axis leans 2 degrees, so that point lies 1.01 mm (back feet) and 1.33 mm (front feet) further forward than the
E-nut, in plan. Centred under the E-nut instead, the 1.5 mm wall would shrink to about 0.2.

Across, not lengthwise: the beans' round ends then come out towards the box's sides, and the sideways tipping edge
stays where the cones put it (5.6).

The pads are pressed into the pockets. The gel is tacky; the pocket holds it sideways. (Claude's call: no glue, as
under the head.)

Amended 2026-12-26 (crossover-on-the-floor design, 8.2): the beans' ends stand 15.4 mm apart (the gap at their waists
29.4), and the pair's waist lies 4.5 mm outboard of the bolt (towards the nearer side face), so the beans' outer ends
are 20 mm past the side face (x +-150) and their inner ends 75 mm inside it (x +-55). The counterbore keeps 1.5 mm of
plastic to each pocket at their new place (1.514 as built). The two beans make an oblong 95 x 63.4; the pockets are
still the outline plus 0.25 mm, 1 mm deep, centred front to back on the point where the bolt's axis meets the bottom
face. The beans still lie across the box, hollow sides facing; their round ends now reach past the box's sides, which
moves the sideways tipping edge out (5.6).

### 5.3 The foot

- **Top:** a flat round face 60 mm across, against the MDF, square to the bolt, centred on the bolt's axis.
- **Bottom:** the pads' face, flat, lying on the floor's plane. Its outline is the two pockets' outlines grown by 2 mm
  of plastic and joined into one convex outline (about 99.5 x 67).
- **Body:** the convex hull of the top circle and the bottom outline: it flares out downwards, most along x.
- **Tilt:** the box leans back, so its underside is higher at the front. Each foot's top face is tilted 2 degrees to its
  bottom face, **rising towards the front of the box** (falling towards the back), so it lies flat on the tilted box
  while the pads lie flat on the floor. The bolt runs square to the top face (2 degrees off vertical), and so do the
  counterbore and its seat.
- **Heights,** from the bottom face to the top face along the bolt's axis:
  - back feet 29.00 mm: with a pad's 1 mm out, the box's underside 30.0 mm above the floor at the back feet, which puts
    the tweeter at 906.24 on the box as it is (`tweeter_above_floor(771, 30)`);
  - front feet 38.04 mm: 9.04 more (the feet are 259 mm apart front to back; 259 x tan 2 degrees).
- **Bolt seat:** a counterbore Ø25 from the bottom face, 11.25 deep on the bolt's axis, for an ISO 4762 M8 socket-head
  bolt (head Ø13 x 8) on a DIN 9021 washer (Ø24 x 2). The seat is square to the bolt and the bottom face 2 degrees to
  it, so the 11.25 keeps the head's rim at least 1.0 mm inside the bottom face all round (2 mm off the floor with the
  pads' 1 mm). Above the seat a Ø8.5 hole through to the top; plastic above the seat 17.75 (back) and 26.79 (front).
- **Bolts:** back feet ISO 4762 M8 x 40 (washer 2 + plastic 17.75 = 19.75 clamped: 20.25 past the foot, the E-nut's
  full 20 plus 0.25 into the bore); front feet M8 x 50 (2 + 26.79 = 28.79 clamped: 21.21 past the foot, the full 20 plus
  1.21). The bore reaches 32 mm up from the box's underside.
- **Turn stop:** a hardened steel dowel pin ISO 8734 Ø6 x 16, glued with epoxy 8 mm deep into a Ø6.1 hole in the foot's
  top face, 20 mm from the bolt towards the back of the box; its other 8 mm go into a Ø6.5 hole 9 deep (corrected
  2026-12-25 in the final review: 11 deep, because 9 left no room for the drill's point) drilled in the bottom. The same place on all four feet: no foot can go on turned round. (Claude's call: a steel pin, not a printed
  peg, so the foot can print top face down, 5.5.)
- **Front and back:** two of each. A front foot and a back foot differ only in height; the left and right feet are the
  same part.

Amended 2026-12-26 (crossover-on-the-floor design, 5.5 and 8.2):
- **Top:** a 60 x 60 square with R6 corners, centred on and square to the bolt (was round, Ø60), its edges 2.0 mm inside
  the side face and the front or back face.
- **Bottom:** the two pockets' outlines grown by 2 mm, joined into one convex outline 99.5 x 67.9, 4.5 mm outboard of
  the bolt with the beans. **Body:** the convex hull of the top square and the bottom outline, as before.
- **Heights:** back feet 25.17 mm, front feet 35.51 mm: 10.34 more (the feet are now 296 mm apart front to back;
  296 x tan 2 degrees). Plastic above the seat 13.92 (back) and 24.26 (front).
- **Bolts** stay M8 x 40 (back) and M8 x 50 (front): 2 + 13.92 = 15.92 clamped, 24.08 past the foot (the E-nut's 20
  plus 4.08 into the bore, 29.3 allowed); 2 + 24.26 = 26.26 clamped, 23.74 past (the full 20 plus 3.74).
- **Turn stop:** the pin stays 20 mm from the bolt towards the box's middle, so that it lands in the corner block:
  behind the bolt on the front feet, **in front of it on the back feet** (at 32 mm from the back face, a pin behind the
  bolt would land under the back panel). The foot still cannot go on turned round.
- **Four parts:** with the beans outboard, a left foot is the mirror image of a right one: `BX_FootFrontLeft`,
  `BX_FootFrontRight`, `BX_FootBackLeft`, `BX_FootBackRight`. Each carries its corner's letters, FL, FR, BL or BR, 8 mm
  tall, cut 0.6 mm into its top face 18 mm from the bolt on the side away from the pin, reading right when the top face
  is looked at: hidden once fitted, read while fitting. They print top face down as short bridges a stroke wide.
- **Mass,** solid PETG as built: back feet 147.8 g, front feet 213.1 g (`box/feet_report.json`).

### 5.4 Where the feet go

| | x (head coordinates) | from the box's left edge | y | from the box front |
|---|---|---|---|---|
| bolt axis at the box's underside (E-nut) | +-79 | 51 and 209 | -64.52 and 194.48 | 52 and 311 |
| turn-stop holes | +-79 | 51 and 209 | -44.52 and 214.48 | 72 and 331 |

The centres stay front to back on the corner blocks' centres; across they move from 28 mm off the side faces (the
cones') to 51 mm, 2 mm inboard of the blocks' centres (x +-81), well inside the blocks (x 51 to 111).

Amended 2026-12-26 (crossover-on-the-floor design, 5.5 and 8.2): the bolts 32 mm in from the side faces and 32 mm in
from the front and back faces (no longer on the blocks' centres); front to back 296 apart.

| | x (head coordinates) | from the box's left edge | y | from the box front |
|---|---|---|---|---|
| bolt axis at the box's underside (E-nut) | +-98 | 32 and 228 | -84.52 and 211.48 | 32 and 328 |
| turn-stop holes | +-98 | 32 and 228 | -64.52 and 191.48 | 52 and 308 |

The E-nuts sit 17 mm across and 20 mm (front) or 17 mm (back) along from their block's centre (21.5 allowed each way);
the turn-stop holes stay inside the blocks.

### 5.5 Printing

PETG, **top face down on the bed**, no supports:
- the body flares out as it rises, at most 19.75 mm over 29 (back feet), 34 degrees from upright;
- the counterbore and the pockets open upwards, so the washer's seat is a floor printed on solid layers, square to the
  bolt and flat, and not a bridge;
- the pads' face prints 2 degrees off the bed, in 0.2 mm steps 5.7 mm wide; the gel takes them up;
- the solid cylinder round the bolt (5.1); 30 % infill elsewhere.

About 70 to 100 g each (Claude's estimate; the build reports the volume).

Amended 2026-12-26 (crossover-on-the-floor design, 8.1 and 8.2): the body now flares out up to 24.25 mm over the back
feet's 25.17, so its flattest face is 45.3 degrees from flat on the back feet and 55.1 on the front ones (44.5 wanted;
the pin hole's faceted cone, 45.1, is the flattest face on every foot). The letters' roofs, 0.6 mm above the bed, print
as short bridges and are checked apart from the flattest face.

### 5.6 Tipping

Sideways the speaker tips about the pads' outer ends: x +-126.5 (79 + 47.5), 3.5 mm inside the side faces, exactly where
the cones' pads put the edge (102 + 24.5), and the box stands at the same 30 mm: with the centre of gravity about 556 mm
up it tips at 12.8 degrees, or with about 33 N pushed sideways at the head's top, the same as on the cones. Front to back
the pads' straight sides span 321.5 mm (y -95.75 to 225.75, about 1 mm further forward with the axis' lean), against 308
for the cones.

Amended 2026-12-26 (crossover-on-the-floor design, 8.2): sideways the speaker now tips about the pads' outer ends at
x +-150, 20 mm past the side faces; the feet's rims make the footprint 304.5 mm wide (the box is 260). On that design's
estimate (centre of gravity about 510 mm up, the crossover on the floor) it tips sideways at 16.4 degrees, or with
about 43 N pushed sideways at the head's top (13.9 degrees, 36 N with the feet 51 mm in). Front to back the pads span
359.4 mm, ending 0.3 mm inside the front and back faces.

### 5.7 The box's height

Unchanged: 771 mm, 50.15 L. With back feet holding the box 30.0 mm up, the tweeter stands at 906.24. The box-build
guide's note that the height waits for the cones' measurement goes; the height is final.

Superseded 2026-12-26 (crossover-on-the-floor design, 5.4 and 5.5): the box is now 774 mm tall with 50.02 L of net
air; the back feet hold its underside 26.17 mm above the floor (the front feet 10.34 mm taller, for the 2 degree
tilt), and the tweeter stands at 906.0 (`box/box_report.json`, `feet`; `box/feet_report.json`). The height stays final.

### 5.8 What changes in the repository

- `box/box_layout.py`: the feet's numbers as one dict (pads, heights, counterbore, bolts, pin) in place of the cones';
  `FOOT_FROM_SIDE` 51; the bottom's holes (E-nut, bore, turn-stop hole); the cones' screw functions (`tilt_front_out`,
  `front_engaged`) give way to the feet's heights; `tweeter_above_floor()` takes the back feet's 30.0. The box's report,
  drawings and cut list follow.
- `box/build_feet.py` (new, Blender, as `build_guards.py`): the two feet, checked and reported in
  `box/feet_report.json`; `box/print/BX_FootFront.stl` and `BX_FootBack.stl`.
- `box/build_box.py`: the assembly shows the printed feet, the pads, the bolts and the pins in place of the cones.
- `docs/box-build.md`: the parts list (the cones, their screws, nuts and washers out; the feet, eight bean pads (source in section 9), two
  M8 x 40 and two M8 x 50, four DIN 9021 washers, four dowel pins, threadlocker in), the tools (a torque screwdriver
  reaching 1.5 Nm with a 6 mm hex bit), the bottom's drilling (section 5.5: the holes move and the pin holes are added),
  the feet (section 12), and the box's height as final.
- Tests for all of it, and the to-do list. The head's files are not touched (the feet read the bean's numbers from
  `head/layout.py` and the head's mass from its report).

## 6. Checks (the build and the tests)

1. The pads' pockets: outline plus 0.25, the pocket depth deep; 1.5 mm or more of plastic between the counterbore and
   each pocket, measured on the built mesh.
2. Nothing but the pads reaches the floor plane: the bolt head's rim 1.0 mm or more inside the bottom face all round.
3. The top face 2.00 degrees to the bottom face, rising towards the front; the bolt axis square to the top face.
4. Heights 29.00 (back) and 38.04 (front) along the bolt's axis; the tweeter 906.0 to 906.5 above the floor.
5. The bolt's thread in the E-nut: its full 20 mm on both lengths; the tip no higher than 32 mm above the box's underside.
6. The pin 20 mm behind the bolt, and its hole in the drawing at the same place; each foot's top inside the box's outline
   and each pin hole inside its corner block.
7. Each foot closed (no open edges), printable top face down without supports: no face that faces the bed but the top
   face, nothing flatter than 45 degrees from upright.
8. The speaker's tipping angle sideways no smaller than on the cones (12.8 degrees at the estimated centre of gravity).
9. The box's air unchanged (50.15 L, `box_layout.problems()` empty).

## 7. Left to the builder

The mesh resolution; how the hull is made (bmesh's convex hull, or a loft); the pin hole's chamfer; the slicer's
settings beyond the solid core; the drawing sheet's layout.

## 8. Calls Claude made (for the owner to check)

- The box stays 771 mm and 50 L: the feet hold it 30 mm up (back), as the box's height had assumed, rather than a box
  taller by 8 mm on lower feet, which would have changed the air and with it the radiators' weights and the crossover.
- The beans across the box, hollow sides facing, 14.5 mm apart at their ends.
- The large DIN 9021 washer, 1.5 Nm by torque and threadlocker, a solid core round the bolt. The threadlocker stays
  medium strength (owner, 2026-12-26), after the final review suggested low strength because undoing a bolt later
  could turn the zinc E-nut in the MDF.
- A steel dowel pin as the turn stop, so the foot prints top face down and the washer's seat prints flat.
- Foot centres 51 mm from the side faces.
- No glue under the pads.

## 9. Unknowns, to settle before printing

- **The gel's squash and creep.** A pad 2 mm thick in a 1 mm pocket stands 1 mm out. If the gel squashes or creeps
  most of that millimetre under about 20 kPa (four times that at the design load), the plastic reaches the floor. One
  bean under about 4 kg (the static load on one pad) overnight, its thickness measured with a caliper before and after,
  settles it: a squash of 0.5 mm or more makes the pockets 0.5 deep (1.5 out), and the feet 0.5 shorter so the box stays
  30 up. The same number gives the speaker's bounce on the gel: thin gel under about 28 kg bounces somewhere in the bass
  (Claude's rough estimate 40 to 80 Hz), and gel isolates only above about 1.4 times that; that belongs to the speaker's
  measurement.
- ~~How many bean pads, and from where~~ Answered (owner, 2026-12-25): the AliExpress listing of clear silicone drum
  dampers, item 1005006132203784, which sells both of the project's pads (the head's ovals too). On 2026-12-25 its
  variants were 16 PCS (4 beans + 12 ovals) CHF 6.08, 6 in stock; 26 PCS (2 beans + 24 ovals) CHF 7.31, 1 in stock;
  10 PCS (4 beans + 6 ovals) CHF 6.79, none in stock. The pair needs 18 beans (16 under the feet, 1 under each head)
  and 12 ovals (6 under each head): five 16 PCS packs give 20 beans and 60 ovals for CHF 30.40, less whatever the owner
  already has. The listing gives the bean as 100 x 26 x 3 mm and the oval as 33 x 26 x 2; the design keeps the owner's
  caliper figures (bean 95 x 24 x 2, waist 17). A bean 3 mm thick would stand 2 mm out of its pocket and lift the box
  1 mm (tweeter 907.2): no change needed, and the squash test above shows which it is.
  Alternative (owner, 2026-12-25): AliExpress item 1005007010249593, Miwayer "24 Stück Trommeldämpfer", 6 beans and
  18 ovals a pack, clear CHF 4.37 (9 in stock) or black CHF 6.52 (41 in stock) on 2026-12-25; the listing gives the
  bean as 10 x 2.5 cm and the oval as 3.3 x 2.5 cm, no thickness. Three clear packs give exactly the pair's 18 beans
  (and 54 ovals) for CHF 13.11; four give 6 spare for CHF 17.48. Pads from another seller may not match the owner's
  95 x 24 x 2: the pockets allow 0.25 mm all round, so measure one bean of the batch that will be used before printing
  anything; the sizes live in one place (head/layout.py BEAN_L, BEAN_W, BEAN_WAIST, PAD_T), which the head's pocket and
  the feet's pockets both read.

Prior art checked: IsoAcoustics GAIA (steel pods with an elastomer inside, threaded M8, sold in weight bands because the
spring must suit the load; hifiplus.com review, the GAIA manual), Sorbothane pads (Isolate It), a paid printable
isolation pad on CGTrader. None is a printed foot on gel to copy; the foot is a simple solid of the project's own, built
with the project's Blender tools as the guards are. Bolt squeeze from torque: T = K F d (Shigley; VDI 2230).
