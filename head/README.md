# The closed flower head

The mid/tweeter head of a **passive 3-way speaker with passive radiators** (the project's plan:
`../passive_3_way_speaker_build_plan.md`). A SICA 5.5 C 1.5 CP coax sits in a sealed, printed bubble shaped like a
flower. The head rests on the plain MDF box that holds the SB23 woofer, the two side-firing SB20PFCR-00 passive
radiators and the crossover. **Nothing here is a transmission line.** Only the flower's shape, and the scripts that
build and check it, come from the earlier transmission-line project (TL v2, `printed-transmission-line-speaker` at
commit `7afe734`).

> **Built to the 2026-12-22 revision. Before printing: the owner's measurements (cable, cone exit, box width and
> depth), the slicer check, the test pieces (seat, foot, seam, magnet).** See "Before printing" below.

Design: `../docs/superpowers/specs/2026-12-22-head-revision-design.md` (the revision: four feet outside the bubble on a
base plate, the bubble at 0.75 scale, a tail to a rounded tip with an O-ring seam) with
`../docs/superpowers/specs/2026-12-23-rear-cap-lower-screws-design.md` (two more seam screws low on the flanks, the
lowest magnet's opening marked, the head as a 3D file, `closed_head.glb`), on top of
`../docs/superpowers/specs/2026-12-18-closed-head-design.md` (with its 2026-12-19 revision for the SICA 5.5). Plans:
`../docs/superpowers/plans/2026-12-22-head-revision.md` and `../docs/superpowers/plans/2026-12-18-closed-head.md`.

As built (`closed_head_report.json`): **6.0 L of air** for the coax (5.992 L net of the driver, the cage and the
scoops; Qtc 0.43, roll-off 85.5 Hz), **6.69 kg** with the driver, the tail, the wool and the hardware, its centre of
gravity at Y −49.2, between the front top pads and the rear feet's pads. The crossover's part values were fitted to the
bubble of 2026-12-19 and have **not yet been refitted** to this one; the system model puts the change at about +0.24 dB
for the mid at 220 Hz. The refit waits for the response-mismatch investigation (`../tasks/todo.md`).

## The parts (`print/`, each turned as it prints)

| File | What it is |
|---|---|
| `CH_Head.stl` | the flower, the waveguide, the driver seat, the bubble's front part with the wool holder (it also braces the bubble), the 8 mm base plate with the four feet (stud slots, pad pockets), a scoop in the bubble's side over each front foot, the two cable bosses on the lower flanks with W (woofer, left) and T (tweeter, right) cut into the bubble beside them, and the socket the tail fits into. Printed nose up on its seam face; supports only under the face that rests against the baffle. The file also holds the ribs' snap-off support inside the socket (orange in `renders/39_rib_support_section.png` and `40_rib_support_from_behind.png`): take it out after printing (see Printing) |
| `CH_Tail.stl` | the bubble's tail, carrying the taper to a rounded tip (the end of a Ø40 ball). Its spigot carries the O-ring and six bosses with threaded inserts for the seam screws: the seat's type, self-tapping, M4 inside and M6 outside, in Ø5 × 14 holes. Printed tip up on the spigot's front end; supports only under its seam face, outside the part |
| `CH_Ring.stl` | the ring that covers the coax's six screws |
| `CH_Guard.stl`, `CH_GuardPlugs.stl` | the coax's X protector, held by four magnets; the plugs close its feet |
| `CH_MagnetTest.stl` | one magnet seat, to try the magnets before printing the head |
| `CH_DrillGuide.stl` | lies on the box top against the baffle and the sides; its four bores guide the drill for the studs' inserts, and a 3 mm pilot bore marks the cable hole |
| `CH_CableGuide.stl` | print two: the cords' way through the box top, one guide glued on the top and one under it. A Ø56 lip to glue or silicone to the MDF, a body standing 10 mm off it with a channel for each cord (W and T cut beside them), and a pocket for butyl putty round the cords |
| `CH_FootTest.stl` | a piece of the head round a front foot: its slot, its pad's land and its scoop, to try the stud, the nut and the spanner |
| `CH_CornerTest.stl` | a piece of the head's front corner: a front pad land and the face that prints on supports |
| `CH_SeamTest.stl` | the seam's two rings side by side on one bed: the head's (socket, lead-in, countersinks) and the tail's (spigot, O-ring groove, insert bosses). To try the O-ring, the inserts and the screws before the big prints |
| `CH_SeatTest.stl` | the driver seat alone, to try the coax and its inserts |

## How it goes on the box

1. **Drill.** Measure the finished box's width and rebuild with `CH_BOX_W` set to it before printing the guide (the
   studs, the plate and the scoops follow the width). Lay `CH_DrillGuide` on the box top, its lip against the baffle,
   and press it against one side (its side lips stand 0.4 mm off the sides, room for the MDF and the print's
   shrinkage). Drill the four insert holes through its bores (Ø as the inserts ask, at most 15 mm deep; a collar on the
   drill). Drill a 3 mm pilot through the small bore at the back for the cable hole, take the guide off and open the
   pilot up to 12 mm. In box terms, measured from the baffle face and from the box's centre line (the cable hole lies
   on the centre line, 280.3 mm behind the baffle face, under the tail, whatever the width):

   | Box width | Studs: from the centre line | Studs: behind the baffle face |
   |---|---|---|
   | 251 (the narrowest) | 95.5 mm either side | 115.3 and 205.3 mm |
   | 260 | 100 mm either side | 115.3 and 205.3 mm |
   | 300 | 120 mm either side | 115.3 and 205.3 mm |

   The build refuses a narrower box: up to 250.7 mm the bubble's belly (Ø250.73) would stand past the box's sides,
   and the width check stops the build at once. At 251 the spanner keeps 5.0 mm at the front feet (the scoops follow
   the width) and 9.0 mm to the cords at the rear ones. (Until the cords went to one hole under the tail, 2026-12-23,
   the rear spanner's room to them set the narrowest box at 254.)

   Screw in the inserts, then the four M6 studs with thread locker.

   **Cable guides.** Both cords (the woofer's and the tweeter's, flat 14 AWG twin cord, 8 × 4 mm) come up from inside
   the box through one guide under the top panel, the 12 mm hole and a second guide on the top. Each guide has two
   channels, the woofer's marked W and the tweeter's T: W goes on the left as seen from the front, on both. The top
   guide lies lip down, its letters read from behind the speaker; the inside one is the same part turned over, lip up
   against the panel's underside (fit it before the top panel is closed, or reach it through the woofer's hole). Thread
   the cords through both, glue or silicone both lips to the MDF (the cords centre each guide over the hole) and fill
   each guide's pocket with butyl putty round the cords: that seals the box's air at the hole.
   `renders/38_cable_guide_from_above.png` shows the top one.
2. **Magnets and pads, with the head still off the box.** Set the four Ø20 × 6 magnets in their pockets, each pushed
   down its channel with a rod. Three channels open behind the flare. The lowest one opens on the face that rests
   against the baffle, closed by a 0.5 mm print skin inside a shallow horseshoe groove: push the skin through first.
   Then put the eight gel pads in their pockets: two on the top lands at the front, two on the lands of the face that
   rests against the baffle, and one under each foot, 30 mm ahead of its slot. `renders/10_box_side_from_behind_below.png`
   shows the faces that rest on the box, with the pockets and the groove.
3. **Lower the head onto the studs, with the tail off,** and push it back until the front pads touch the baffle and
   squeeze by 0.5 mm: a 0.5 mm feeler gauge just slides between a front land and the baffle. The slots (±4 mm) only
   take up drilling errors; the front pads set where the head sits.
4. **Nuts.** On each stud, on top of the plate and in the open: a rubber washer, a steel washer and an M6 nut. Turn
   them with a 10 mm open-end spanner coming in from the box's side. It has room to swing ±20° at every foot: at the
   front feet the scoops in the bubble's side leave 5.0 mm round the spanner's head, at the rear feet 10.7 mm with the
   cables in place (27.5 mm to the head itself; in a 260 box). The front nuts sit under the belly's overhang and show
   from the side only. Tighten evenly until the 0.5 mm feeler just slides under the top lands.
5. **Cables.** Each cord goes from its channel in the top guide into the mouth of the cable pipe on its side of the
   bubble, marked with the same letter: W on the left flank, T on the right (each pipe 55° either side of straight
   down, near the seam). The pipe leans 45°, pointing down and back. Reach in through the open seam (Ø141) and lead each
   cord forward to the coax's opening. Outside, lay each cord from its pipe back along the flank, behind the seam, and
   then across under the tail to just above its channel, and down into it (`renders/37_cable_entry_left_W.png` and
   `37_cable_entry_right_T.png`). Measured as the flat cord at its widest way round (4 mm either side of its centre
   line), that way stays 9.8 mm from every part of the head and the tail. The sharpest turn is the last, where each
   cord turns down into the guide (about 95°), in the room under the tail. Seal each pipe with butyl putty.
6. **Wool and tail.** Put the wool in through the seam opening and lace a thread net through the eyes that hold it: five
   fins in the neck, ten gussets on the wool holder's widest hoop and three fins in the tail's cone
   (`renders/41_tail_fins.png`). Grease the O-ring and the
   socket's bore lightly (silicone grease), roll the O-ring into the groove on the tail's spigot, and slide the tail
   in straight, its ornament stripe in line with the head's. Fit the six countersunk M4 screws into the inserts, two low
   on the flanks (72° either side of straight down) and four higher up. Push the tail fully home first: the screws sit
   square to the bubble's slope, so they hold the tail straight but do not pull it in. Tighten them evenly; their
   heads sit flush. A straight 2.5 mm hex driver with a handle up to 30 mm across reaches each one along its axis.
7. **Coax.** Plug the coax in, seat it with its six screws, then the ring and the protector.

None of this touches the bubble's sealed air except the O-ring seam and the two putty seals in the pipes. The box's
air is sealed at the cable hole by the guides' glued lips and their putty.

**Taking it off:** take the protector and the ring off, undo the coax's six screws, pull the coax forward and unplug
it. Undo the six seam screws and pull the tail straight back. Draw the cables out of the pipes (take the putty out
first), undo the four nuts from the box's side and lift the head off. The cables stay in the box, through the
guides, whose putty is not disturbed.

**Hardware:**
- Feet: 4 M6 threaded inserts for wood (about 13 mm), M6 threaded rod (4 × about 34 mm), 4 rubber washers (M6, about
  Ø20 × 3), 4 steel washers (DIN 125), 4 M6 nuts (DIN 934); a 10 mm open-end spanner (DIN 3110).
- 8 gel pads 32 × 25 × 2.
- Seam: 6 countersunk screws ISO 10642 M4 × 20, 6 self-tapping threaded inserts of the seat's type, M4 inside and M6
  outside, 8 mm long (Ø5 hole, 14 deep; not heat-set inserts, which want a larger hole), each driven at least 1.8 mm
  below the centre of its hole's mouth (flush, its front side would stand 1.6 mm proud and stop the tail), and one
  O-ring 140 × 132 × 4 (OD × ID × cross-section, the owner's chosen supplier ring), with silicone grease. The screw's length follows from the
  model: it runs 11.5 mm from the top of its head to the spigot, and with the insert sunk 1.8 mm the insert's thread
  starts about 13.3 mm below the head's top. An M4 × 20 then engages 6.7 mm of the 8 mm insert (13.3 + 8 = 21.3) and
  ends 5.5 mm short of the hole's end. For another insert, take 13.3 mm plus its length, at most 25.5 mm.
- The coax's six low-head M4 screws (NBK SSHS-M4, 14–16 mm; check NBK's drawing before ordering) in M4/M6 inserts,
  silicone for the seat's groove.
- Four Ø20 × 6 magnets (in the head) and four Ø20 × 2 steel discs (in the protector's feet).
- Butyl putty for the two cable pipes and the two cable guides' pockets; wood glue or silicone for the guides' lips.
- No joint bolts and no gasket: the seam is sealed by the O-ring alone.

## Before printing

1. **The owner's measurements,** each followed by a rebuild:
   - the cable: `CABLE_LOBE_D` and `CABLE_PITCH` in `build_closed_head.py` (4.0 mm per conductor today, or
     `CH_CABLE_LOBE_D` for one build; the pipes follow them, and the build checks 2.5 mm of plastic round each; the
     cable's route in the spanner and clearance checks follows them too, as the cord's half-width). The 12 mm hole
     takes a cord of at most 4.18 mm a conductor (the report's `cable_guide.max_lobe_d_mm`, at today's 4 mm pitch):
     the build stops on a thicker one, and a thicker cord needs a larger hole (`CABLE_HOLE_D` in `layout.py`);
   - the coax's cone exit angle (23° is an estimate): measure a real SICA 5.5 with a profile gauge;
   - your 10 mm open-end spanner: its head across the jaws and its handle's width. The model takes a head 24 mm
     across (radius 12) and an 11 mm handle (`SPANNER` in `layout.py`; DIN 3110's sizes are not yet looked up). The
     front feet's room is exactly 5.0 mm by construction (each scoop's face is cut the spanner's reach plus 5 mm from
     its stud), so a bigger head needs the scoops redone: set `SPANNER` and rebuild. `CH_FootTest` tries it;
   - the finished box's width (`CH_BOX_W`) and depth (`CH_BOX_D`): the tip must stay inside the box's back, and the
     build refuses a depth that would leave it out; it refuses a width under 250.73 mm, the bubble's belly (251 is the
     narrowest whole millimetre; see "How it goes on the box").
2. **The slicer check** (not run yet: the slicer waits for the owner's yes to download it). Look at the preview for:
   - **the ribs' support.** The wool holder's five ribs run along the bubble's wall to the socket. Their rear edges, 29 mm
     above the bed, stand on a support that is part of the head's file: five 3 mm plates on the bed, tied by a ring, each
     touching its rib only through six tabs 1.6 × 1.6 mm that cross a 2 mm gap from 27 to 29 mm up
     (`closed_head_print_check.json`, `head.rib_supports`). Check that the slicer prints the tabs as solid pillars and that
     the rear edges bridge the 5.5 to 8.3 mm between them. The blocker below does not touch it: a blocker stops only the
     slicer's own supports.
   - **the settings:** load `analysis/slicer_check/base.ini`, then `head.ini` or `tail.ini` (each explains its
     numbers). Both turn supports on, from the build plate only (organic).
   - **supports only where they belong:** under the head's front contact face, and under the tail's seam face (a 7 mm
     ring round the spigot, 28 mm above the bed, outside the part). Nothing inside the bubble needs a support. The
     O-ring groove stays empty without a blocker: its ledge stands over the 2 mm lip, and "build plate only" puts no
     support on the part.
   - **a support blocker in the head:** the bubble opens to the bed through the socket. Add a cylinder **Ø154** on the
     socket's axis, from the bed to the top of the print, so that no tree grows up through it. The mouth on the bed is
     Ø143.7 (the bore, Ø141.1, opened by the lead-in, 1.3 mm a side); 5 mm all round for placing it by eye gives 153.7,
     rounded up. It stays inside the seam face's outer edge (Ø154.8), so it blocks nothing outside the head.
   - **the seam's two overhangs:** on the tail, the O-ring groove's rear wall is a flat ledge 2.9 mm wide, 7.4 mm above
     the bed (it prints as a short overhang; a support in the groove would not come out); on the head, each
     countersink's side toward the seam leans 73° and is about 2.4 mm wide. If a countersink prints rough, finish it
     with a 90° countersink bit.
   - **the tail's thinnest part:** the 2 mm lip in front of the O-ring groove, on the bed (between the spigot's front
     end and the groove).
3. **The test pieces, before the big prints:**
   - `CH_SeamTest` first. Fit the O-ring in it and slide the two rings together. The two parts' print errors add up: a
     bore printed 0.2 mm small with a groove bottom 0.2 mm large gives a fill of 0.86 and a squeeze of 32.5 %, past
     the usual 85 % and 30 %. The test ring shows the real fit. It also tries the lead-in, the inserts (sunk 1.8 mm),
     the screws and both overhangs above.
   - `CH_SeatTest` with the coax and its inserts; `CH_FootTest` with a stud, the washers, the nut and the spanner;
     `CH_MagnetTest` with the magnets and the discs; `CH_CornerTest` for the supported face.

## Printing

| Part | Stands on | Bed (mm) | Height (mm) | Supports |
|---|---|---|---|---|
| `CH_Head` | its seam face (Y 110), nose up | 381 × 381 | 267.7 | under the front contact face only, from the bed; blocker Ø154 in the socket (`head.ini`) |
| `CH_Tail` | its spigot's front end (Y 82), tip up | 155 × 155 | 148.9 | under its seam face only, from the bed (`tail.ini`) |
| `CH_SeamTest` | the head's ring on its seam face, the tail's on its spigot's end | 350 × 186 | 31.0 | under the tail ring's seam face, from the bed (`tail.ini`) |
| `CH_CableGuide` (print two) | its lip, end face up | 56 × 56 | 10.0 | none (`guide.ini`, as the drilling guide) |

All fit the Kobra 3 Max's bed (420 × 420, 500 high). The base plate stands upright with its rear end on the bed. The
print check (`closed_head_print_check.json`) finds no overhang flatter than 45° in the head's or the tail's air, apart
from the ribs' rear edges on their support (6.0 cm², counted apart as `on_support`).

**After printing the head, take the ribs' support out.** It stands in the socket, orange in
`renders/40_rib_support_from_behind.png`. Each of the five plates meets its rib through six tabs, 28 mm in from the seam
face. Snip the 30 tabs with flush cutters through the joint opening, cutting close to the rib, then lift the support out
in one piece (it clears the bore by 8 mm). Every tab stands inside the tail's spigot bore (out to r 62.5; the bore is
r 64.35), so a nub left on a rib meets only air when the tail goes in. Weight, air volume and pictures are those of the
head without the support.

## Build and check

From `head/`, with Blender 5.3 (`B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"`):

```bash
"$B" -b --factory-startup --python build_closed_head.py        # builds closed_head.blend and closed_head_report.json
"$B" -b closed_head.blend --python analysis/audit_closed_head.py
"$B" -b closed_head.blend --python analysis/audit_shape.py
"$B" -b closed_head.blend --python analysis/print_check.py
"$B" -b closed_head.blend --python analysis/export_stl.py      # print/*.stl
"$B" -b closed_head.blend --python analysis/export_seat_test.py
"$B" -b closed_head.blend --python analysis/export_model.py    # closed_head.glb: the head alone, assembled, to look at
python -m pytest tests -q
```

`CH_BOX_W=251` (or 300, or the measured width) builds for another box width, `CH_BOX_D` for another depth; with
`CH_OUT=closed_head_w251` its files get their own names (they are not tracked).

## What the files hold

| File | Contents |
|---|---|
| `closed_head_report.json` | everything the build measured and checked: seat, ring, guard, pads, plate, feet and the spanner's room, scoops, cable pipes and their routes, bubble and tail, the seam (O-ring gland, screws, inserts), volume and mass, booleans, drilling guide, test pieces |
| `closed_head_shape_audit.json` | the shape audit: wall thickness, open spaces, the leak test (the O-ring groove is the only sealed pocket), ray checks round the waveguide |
| `closed_head.glb` | the head alone as one 3D file: the head, the tail, the ring and the protector as assembled, one colour each, in metres. It opens in Windows 3D Viewer or any glTF viewer; without stored normals it shows flat facets |
| `closed_head_print_check.json` | each part on the bed: fit, footing, overhangs; where supports go (the head's front face, the tail's seam face); the seam's two named overhangs, the tail's 2 mm lip and the ribs on their snap-off support |

## Licences

The code is MIT (`../LICENSE`); the design is CC BY-SA 4.0 (`../LICENSE-DESIGN.txt`), both as TL v2. The two
licences cover the whole repository, as `../README.md` sets out.

## Decisions this build adds (for the owner to check)

1. **Slicer: PrusaSlicer, not OrcaSlicer** (TL v2's checks are written for PrusaSlicer). Not installed yet: slicing
   waits for the owner's yes to download it.
2. **The drilling guide is a 20 mm frame printed upside down**, so its lips can reach down the baffle and the sides.
3. The revision's own calls (the 0.75 scale, one base plate, eight pads, the seam joint, the seam screws' places, the
   socket's length, and the rib legs that carried the cage's hub to the bed until 2026-12-23) are listed in the design's "Left to the
   builder" and "Claude's calls".
4. **The two low seam screws, the groove round the lowest magnet's opening and the 3D file** (2026-12-23,
   `../docs/superpowers/specs/2026-12-23-rear-cap-lower-screws-design.md`): Claude's calls there are the 150° limit on
   the seam between neighbouring screws, the hex driver's 100 mm and its 30 mm handle, and the groove's horseshoe
   shape, which runs out into the notch along the face's top edge.
5. **The cable entries** (2026-12-23, `../docs/superpowers/specs/2026-12-23-cable-entries-design.md`): Claude's calls
   there are the guide's sizes (lip Ø56 × 3, where the conversation said Ø44, and body Ø36), the hole at Y 165 on the
   centre line, the letters' place, size and depth, the cords' way through a point behind the seam and down into each
   channel from 10 mm above it, and the room limits round the guides.
6. **The anchored wool holder** (2026-12-23, `../docs/superpowers/specs/2026-12-23-anchoring-design.md`): the owner ruled
   that nothing inside may hang free and chose snap-off supports for the ribs. Claude's calls there: the rear edge 1 mm
   ahead of the spigot's end with a 45° step onto the ring; six tabs a rib, 1.6 mm square, across a 2 mm gap; the plates and
   tabs out to r 62.5, inside the spigot's bore so that a nub cannot stop the tail, and their ring; the fins 12 mm high with a
   6 mm top (with the first 4 mm top the eye's web came out at 2.37 mm where the neck's wall flares); the tail fins' steeper
   ramp; and the gussets 15 mm long and 2.4 mm thick.

The coax's cone exit angle (23°) is an estimate. Measure a real SICA 5.5 with a profile gauge before printing, and
rebuild with the measured value.
