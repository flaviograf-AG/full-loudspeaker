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
base plate, the bubble at 0.75 scale, a tail to a rounded tip with an O-ring seam), on top of
`../docs/superpowers/specs/2026-12-18-closed-head-design.md` (with its 2026-12-19 revision for the SICA 5.5). Plans:
`../docs/superpowers/plans/2026-12-22-head-revision.md` and `../docs/superpowers/plans/2026-12-18-closed-head.md`.

As built (`closed_head_report.json`): **6.0 L of air** for the coax (5.995 L net of the driver, the cage and the
scoops; Qtc 0.43, roll-off 85.5 Hz), **6.68 kg** with the driver, the tail, the wool and the hardware, its centre of
gravity at Y −49.4, between the front top pads and the rear feet's pads. The crossover's part values were fitted to the
bubble of 2026-12-19 and have **not yet been refitted** to this one; the system model puts the change at about +0.24 dB
for the mid at 220 Hz. The refit waits for the response-mismatch investigation (`../tasks/todo.md`).

## The parts (`print/`, each turned as it prints)

| File | What it is |
|---|---|
| `CH_Head.stl` | the flower, the waveguide, the driver seat, the bubble's front part with the wool holder (it also braces the bubble), the 8 mm base plate with the four feet (stud slots, pad pockets), a scoop in the bubble's side over each front foot, the two cable bosses on the lower flanks, and the socket the tail fits into. Printed nose up on its seam face; supports only under the face that rests against the baffle |
| `CH_Tail.stl` | the bubble's tail, carrying the taper to a rounded tip (the end of a Ø40 ball). Its spigot carries the O-ring and four bosses with threaded inserts for the seam screws: the seat's type, self-tapping, M4 inside and M6 outside, in Ø5 × 14 holes. Printed tip up on the spigot's front end; supports only under its seam face, outside the part |
| `CH_Ring.stl` | the ring that covers the coax's six screws |
| `CH_Guard.stl`, `CH_GuardPlugs.stl` | the coax's X protector, held by four magnets; the plugs close its feet |
| `CH_MagnetTest.stl` | one magnet seat, to try the magnets before printing the head |
| `CH_DrillGuide.stl` | lies on the box top against the baffle and the sides; its four bores guide the drill for the studs' inserts, and two 3 mm pilot bores mark the cable holes |
| `CH_FootTest.stl` | a piece of the head round a front foot: its slot, its pad's land and its scoop, to try the stud, the nut and the spanner |
| `CH_CornerTest.stl` | a piece of the head's front corner: a front pad land and the face that prints on supports |
| `CH_SeamTest.stl` | the seam's two rings side by side on one bed: the head's (socket, lead-in, countersinks) and the tail's (spigot, O-ring groove, insert bosses). To try the O-ring, the inserts and the screws before the big prints |
| `CH_SeatTest.stl` | the driver seat alone, to try the coax and its inserts |

## How it goes on the box

1. **Drill.** Measure the finished box's width and rebuild with `CH_BOX_W` set to it before printing the guide (the
   studs, the plate and the scoops follow the width). Lay `CH_DrillGuide` on the box top, its lip against the baffle,
   and press it against one side (its side lips stand 0.4 mm off the sides, room for the MDF and the print's
   shrinkage). Drill the four insert holes through its bores (Ø as the inserts ask, at most 15 mm deep; a collar on the
   drill). Drill 3 mm pilots through the two small bores for the cable holes, and open them up for the grommets
   afterwards. In box terms, measured from the baffle face and from the box's centre line (the cable holes sit 20 mm
   inside the rear studs, so they follow the width as the studs do):

   | Box width | Studs: from the centre line | Studs: behind the baffle face | Cable holes: from the centre line | Cable holes: behind the baffle face |
   |---|---|---|---|---|
   | 254 (the narrowest) | 97 mm either side | 115.3 and 205.3 mm | 77 mm either side | 250.3 mm |
   | 260 | 100 mm either side | 115.3 and 205.3 mm | 80 mm either side | 250.3 mm |
   | 300 | 120 mm either side | 115.3 and 205.3 mm | 100 mm either side | 250.3 mm |

   The build refuses a narrower box. Up to 250.7 mm the bubble's belly (Ø250.73) would stand past the box's sides,
   and the width check stops the build at once. From 251 to 253 mm the spanner at the rear feet would have less than
   5 mm of room to the cables (4.57 mm at 251, 4.93 at 253), and the spanner check stops the build. 254 keeps 5.1 mm.

   Screw in the inserts, then the four M6 studs with thread locker.
2. **Pads.** Put the eight gel pads in their pockets: two on the top lands at the front, two on the lands of the face
   that rests against the baffle, and one under each foot, 30 mm ahead of its slot.
3. **Lower the head onto the studs, with the tail off,** and push it back until the front pads touch the baffle and
   squeeze by 0.5 mm: a 0.5 mm feeler gauge just slides between a front land and the baffle. The slots (±4 mm) only
   take up drilling errors; the front pads set where the head sits.
4. **Nuts.** On each stud, on top of the plate and in the open: a rubber washer, a steel washer and an M6 nut. Turn
   them with a 10 mm open-end spanner coming in from the box's side. It has room to swing ±20° at every foot: at the
   front feet the scoops in the bubble's side leave 5.0 mm round the spanner's head, at the rear feet 6.2 mm with the
   cables in place (27.5 mm to the head itself; in a 260 box). The front nuts sit under the belly's overhang and show
   from the side only. Tighten evenly until the 0.5 mm feeler just slides under the top lands.
5. **Cables.** Each of the coax's two cables comes up out of its box-top hole and goes into the mouth of the cable pipe
   on the bubble's lower flank (55° either side of straight down, near the seam). The pipe leans 45°, pointing down
   and back toward the hole. Reach in through the open seam (Ø141) and lead each cable forward to the coax's opening.
   On its way from the pipe's mouth to the box top, each cable clears the base plate's rear top edge: measured as the
   flat 8 × 4 mm twin cord at its widest way round (4 mm either side of its centre line), its route stays 4.0 mm from
   the plate (and from every other part), whichever way the cord lies. Seal each pipe with butyl putty, and each
   box-top hole with a grommet and silicone.
6. **Wool and tail.** Put the wool in through the seam opening. Grease the O-ring and the
   socket's bore lightly (silicone grease), roll the O-ring into the groove on the tail's spigot, and slide the tail
   in straight, its ornament stripe in line with the head's. Fit the four countersunk M4 screws into the inserts; their
   heads sit flush.
7. **Coax.** Plug the coax in, seat it with its six screws, then the ring and the protector.

None of this touches the sealed air except the O-ring seam and the two putty seals in the pipes.

**Taking it off:** take the protector and the ring off, undo the coax's six screws, pull the coax forward and unplug
it. Undo the four seam screws and pull the tail straight back. Draw the cables out of the pipes (take the putty out
first), undo the four nuts from the box's side and lift the head off. The cables stay in the box.

**Hardware:**
- Feet: 4 M6 threaded inserts for wood (about 13 mm), M6 threaded rod (4 × about 34 mm), 4 rubber washers (M6, about
  Ø20 × 3), 4 steel washers (DIN 125), 4 M6 nuts (DIN 934); a 10 mm open-end spanner (DIN 3110).
- 8 gel pads 32 × 25 × 2.
- Seam: 4 countersunk screws ISO 10642 M4 × 20, 4 self-tapping threaded inserts of the seat's type, M4 inside and M6
  outside, 8 mm long (Ø5 hole, 14 deep; not heat-set inserts, which want a larger hole), each driven at least 1.8 mm
  below the centre of its hole's mouth (flush, its front side would stand 1.6 mm proud and stop the tail), and one
  O-ring 140 × 132 × 4 (OD × ID × cross-section, the owner's chosen supplier ring), with silicone grease. The screw's length follows from the
  model: it runs 11.5 mm from the top of its head to the spigot, and with the insert sunk 1.8 mm the insert's thread
  starts about 13.3 mm below the head's top. An M4 × 20 then engages 6.7 mm of the 8 mm insert (13.3 + 8 = 21.3) and
  ends 5.5 mm short of the hole's end. For another insert, take 13.3 mm plus its length, at most 25.5 mm.
- The coax's six low-head M4 screws (NBK SSHS-M4, 14–16 mm; check NBK's drawing before ordering) in M4/M6 inserts,
  silicone for the seat's groove.
- Four Ø20 × 6 magnets (in the head) and four Ø20 × 2 steel discs (in the protector's feet).
- Butyl putty for the two cable pipes, two grommets for the box-top holes.
- No joint bolts and no gasket: the seam is sealed by the O-ring alone.

## Before printing

1. **The owner's measurements,** each followed by a rebuild:
   - the cable: `CABLE_LOBE_D` and `CABLE_PITCH` in `build_closed_head.py` (4.0 mm per conductor today, or
     `CH_CABLE_LOBE_D` for one build; the pipes follow them, and the build checks 2.5 mm of plastic round each; the
     cable's route in the spanner and clearance checks follows them too, as the cord's half-width);
   - the coax's cone exit angle (23° is an estimate): measure a real SICA 5.5 with a profile gauge;
   - your 10 mm open-end spanner: its head across the jaws and its handle's width. The model takes a head 24 mm
     across (radius 12) and an 11 mm handle (`SPANNER` in `layout.py`; DIN 3110's sizes are not yet looked up). The
     front feet's room is exactly 5.0 mm by construction (each scoop's face is cut the spanner's reach plus 5 mm from
     its stud), so a bigger head needs the scoops redone: set `SPANNER` and rebuild. `CH_FootTest` tries it;
   - the finished box's width (`CH_BOX_W`) and depth (`CH_BOX_D`): the tip must stay inside the box's back, and the
     build refuses a depth that would leave it out; it refuses a width under 254 mm (see "How it goes on the box").
2. **The slicer check** (not run yet: the slicer waits for the owner's yes to download it). Look at the preview for:
   - **the ribs' first layers.** Inside the head's bore five thin ribs stand on the bed, each on a foot 5.4 × 3 mm.
     They widen 1 mm per mm of height, the hub ties them together 52.6 mm up and they reach the wall at 76 to 82 mm
     (`closed_head_print_check.json`, `head.ribs`). Watch that their first layers stick; if they do not, add a brim
     (`brim_type = outer_and_inner`, `brim_width = 3`: the default, outer only, leaves the feet without one) or mouse
     ears to their feet.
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

All fit the Kobra 3 Max's bed (420 × 420, 500 high). The base plate stands upright with its rear end on the bed. The
print check (`closed_head_print_check.json`) finds no overhang flatter than 45° in the head's or the tail's air.

## Build and check

From `head/`, with Blender 5.3 (`B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"`):

```bash
"$B" -b --factory-startup --python build_closed_head.py        # builds closed_head.blend and closed_head_report.json
"$B" -b closed_head.blend --python analysis/audit_closed_head.py
"$B" -b closed_head.blend --python analysis/audit_shape.py
"$B" -b closed_head.blend --python analysis/print_check.py
"$B" -b closed_head.blend --python analysis/export_stl.py      # print/*.stl
"$B" -b closed_head.blend --python analysis/export_seat_test.py
python -m pytest tests -q
```

`CH_BOX_W=254` (or 300, or the measured width) builds for another box width, `CH_BOX_D` for another depth; with
`CH_OUT=closed_head_w254` its files get their own names (they are not tracked).

## What the JSON files hold

| File | Contents |
|---|---|
| `closed_head_report.json` | everything the build measured and checked: seat, ring, guard, pads, plate, feet and the spanner's room, scoops, cable pipes and their routes, bubble and tail, the seam (O-ring gland, screws, inserts), volume and mass, booleans, drilling guide, test pieces |
| `closed_head_shape_audit.json` | the shape audit: wall thickness, open spaces, the leak test (the O-ring groove is the only sealed pocket), ray checks round the waveguide |
| `closed_head_print_check.json` | each part on the bed: fit, footing, overhangs; where supports go (the head's front face, the tail's seam face); the seam's two named overhangs, the tail's 2 mm lip and the ribs' free heights |

## Licences

The code is MIT (`../LICENSE`); the design is CC BY-SA 4.0 (`../LICENSE-DESIGN.txt`), both as TL v2. The two
licences cover the whole repository, as `../README.md` sets out.

## Decisions this build adds (for the owner to check)

1. **Slicer: PrusaSlicer, not OrcaSlicer** (TL v2's checks are written for PrusaSlicer). Not installed yet: slicing
   waits for the owner's yes to download it.
2. **The drilling guide is a 20 mm frame printed upside down**, so its lips can reach down the baffle and the sides.
3. The revision's own calls (the 0.75 scale, one base plate, eight pads, the seam joint, the seam screws' places, the
   socket's length, the rib legs that carry the cage's hub to the bed) are listed in the design's "Left to the
   builder" and "Claude's calls".

The coax's cone exit angle (23°) is an estimate. Measure a real SICA 5.5 with a profile gauge before printing, and
rebuild with the measured value.
