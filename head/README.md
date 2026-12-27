# The closed Q head

The mid/tweeter head of a **passive 3-way speaker with passive radiators** (the project's plan:
`../passive_3_way_speaker_build_plan.md`). A SICA 5.5 C 1.5 CP coax sits in a sealed, printed bubble behind the **Q
front**: a flat ring round the driver that rolls back on a circular arc to three rounded petals, 180 mm from the axis at
the tips (left, up and right; the fourth, pointing down, is cut off flush with the box) and 135 mm in the gaps between
them (on the diagonals, over the front studs). The head rests on the MDF box that holds the SB23 woofer, the two
side-firing SB20PFCR-00 passive radiators and the crossover; its lower part is cut flush with the box, whose two upper
front corners are cut at 45°. **Nothing here is a transmission line.** Only the scripts that build and check the head
come from the earlier transmission-line project (TL v2, `printed-transmission-line-speaker` at commit `7afe734`); the
flower front it also supplied was replaced by Q (2026-12-24).

> **Built to the Q design (2026-12-24, amended 2026-12-25). Its simulation passed: side 1.03, up 1.03, down 1.41
> against the bar's 1.10, 1.03 and 1.52 (see "Head simulation"). Before printing: the owner's measurements (cable, cone
> exit, box width and depth), the slicer check, the test pieces (seam, seat, foot, pads, magnets).** See "Before
> printing" below.

Design: `../docs/superpowers/specs/2026-12-24-q-head-design.md` (the Q front, cut flush with the box, the woofer
232 mm under the coax, the box's corner cuts, the gel pads, the stud holes, the protector's magnets printed in), on top
of `../docs/superpowers/specs/2026-12-22-head-revision-design.md` (four feet outside the bubble on a base plate, the
bubble at 0.75 scale, a tail to a rounded tip with an O-ring seam), `../docs/superpowers/specs/2026-12-23-rear-cap-lower-screws-design.md`
(two more seam screws low on the flanks, the head as a 3D file, `closed_head.glb`) and
`../docs/superpowers/specs/2026-12-18-closed-head-design.md` (with its 2026-12-19 revision for the SICA 5.5). Plans:
`../docs/superpowers/plans/2026-12-24-q-head.md`, `../docs/superpowers/plans/2026-12-22-head-revision.md` and
`../docs/superpowers/plans/2026-12-18-closed-head.md`.

As built (`closed_head_report.json`): **6.0 L of air** for the coax (5.987 L net of the driver, the cage and the
scoops; Qtc 0.43, roll-off 85.5 Hz), **6.55 kg** with the driver, the tail, the wool and the hardware, its centre of
gravity at Y −30.0, 10.8 mm from the gel pads' centre in plan.

The coax's seat follows SICA's own figures (owner, 2026-12-24): the Ø113 cut-out of SICA's sheet and product page (the
basket is Ø112 on the drawing), six holes every 60° on Ø138 (the sheet and the drawing: Ø4.2; the product page: Ø5 on
Ø139, which the M4 inserts would still meet with no margin to spare), a 6.0 mm recess for the 6.0 mm flange, and the
driver's centre of gravity taken from the drawing, 44.5 mm behind the seat face (the Ø102 × 34 motor with its 515 g
magnet). The drawing also shows a 0.5 mm layer over the whole flange front, probably a gasket. It sits in front of the
recess, so the driver stands 0.5 mm proud unless it is peeled off: check it at the seat test print. The crossover was
refitted on 2026-12-27 for the SB23MFCL45-4 mounted flush, with the woofer 232 mm under the coax and 31.4 mm behind it and
the Q head's simulated effect (1.55 mm behind with the ceramic woofer before it;
`../docs/sound-design.md`).

## The parts (`print/`, each turned as it prints)

| File | What it is |
|---|---|
| `CH_Head.stl` | the Q front (the flat ring round the driver, rolled back to the three petals) with the four protector magnets' closed pockets (the magnets go in at a pause in the print), the driver seat, the bubble's front part with the wool holder (it also braces the bubble), the 8 mm base plate with the four feet (a round hole front left, a cross slot front right, slots at the rear), the seven gel pads' pockets and the name GRAF cut into its top beside the bubble on each side (Times New Roman, 0.5 mm deep, read from that side), the faces that follow the box's corner cuts, a scoop in the bubble's side over each front foot, the two cable bosses on the lower flanks with W (woofer, left) and T (tweeter, right) cut into the bubble beside them, and the socket the tail fits into. Printed nose up on its seam face, with no supports. The file also holds the ribs' snap-off support inside the socket (orange in `renders/39_rib_support_section.png` and `40_rib_support_from_behind.png`): take it out after printing (see Printing) |
| `CH_Tail.stl` | the bubble's tail, carrying the taper to a rounded tip (the end of a Ø40 ball). Its spigot carries the O-ring and six bosses with threaded inserts for the seam screws: the seat's type, self-tapping, M4 inside and M6 outside, in Ø5 × 14 holes. Printed tip up on the spigot's front end; supports only under its seam face, outside the part |
| `CH_Ring.stl` | the ring that covers the coax's six screws |
| `CH_Guard.stl`, `CH_GuardPlugs.stl` | the coax's X protector, held by four magnets printed into the head; a magnet in each foot, and the plugs close the feet behind them |
| `CH_MagnetTest.stl` | a piece of the head round one printed-in magnet pocket, one of the protector's feet and one plug: to try the print pause, the magnets' fit and their pull before printing the head |
| `CH_DrillGuide.stl` | lies on the box top, its front lip against the baffle between the two corner cuts and its side lips against the sides behind them; its four bores guide the drill for the studs' inserts, and a 3 mm pilot bore marks the cable hole |
| `CH_CableGuide.stl` | print two: the cords' way through the box top, one guide glued on the top and one under it. A Ø56 lip to glue or silicone to the MDF, a body standing 10 mm off it with a channel for each cord (W and T cut beside them), and a pocket for butyl putty round the cords |
| `CH_FootTest.stl` | a piece of the head round the right front foot: its cross slot, its pad's land and its scoop, to try the stud, the nut and the spanner |
| `CH_PadTest.stl` | two pieces of the head's floor side by side, round the bean's pocket and round a corner oval's, to try the real pads in their pockets before the head |
| `CH_SeamTest.stl` | the seam's two rings side by side on one bed: the head's (socket, lead-in, countersinks) and the tail's (spigot, O-ring groove, insert bosses). To try the O-ring, the inserts and the screws before the big prints |
| `CH_SeatTest.stl` | the driver seat alone, to try the coax and its inserts |

## How it goes on the box

1. **Drill.** Measure the finished box's width and rebuild with `CH_BOX_W` set to it before printing the guide (the
   studs, the plate, the scoops, the corner cuts and the corner pads follow the width). Lay `CH_DrillGuide` on the box
   top, its front lip against the baffle between the two corner cuts, and press it against one side (its side lips,
   which start 2 mm behind the cuts, stand 0.4 mm off the sides, room for the MDF and the print's shrinkage). Drill the
   four insert holes through its bores (Ø as the inserts ask, at most 15 mm deep; a collar on the drill). Drill a 3 mm
   pilot through the small bore at the back for the cable hole, take the guide off and open the pilot up to 12 mm. In
   box terms, measured from the baffle face and from the box's centre line (the cable hole lies on the centre line,
   281.5 mm behind the baffle face, under the tail, whatever the width):

   | Box width | Studs: from the centre line | Studs: behind the baffle face |
   |---|---|---|
   | 251 (the narrowest) | 95.5 mm either side | 116.5 and 206.5 mm |
   | 260 (built and checked) | 100 mm either side | 116.5 and 206.5 mm |
   | 266 (the widest) | 103 mm either side | 116.5 and 206.5 mm |

   The build refuses a narrower box: up to 250.7 mm the bubble's belly (Ø250.73) would stand past the box's sides,
   and the width check stops the build at once. It refuses a wider one too: from 267 mm the two corner ovals, which
   follow the box's corners outwards, would run off the head's floor (the pads' check stops the build at once; a
   300 mm box is refused). Only the 260 box has been built and checked in full with the Q front. At 251 the spanner
   keeps 5.0 mm at the front feet (by construction: the scoops follow the width) and 9.0 mm to the cords at the rear
   ones (measured before Q; at 260 the Q head left the rear room as it was, 10.7 mm). (Until the cords went to one hole
   under the tail, 2026-12-23, the rear spanner's room to them set the narrowest box at 254.)

   Screw in the inserts, then the four M6 studs with thread locker.

   **Cable guides.** Both of the coax's cords (W for its cone, T for its tweeter, flat 14 AWG twin cord, 8 × 4 mm) come up from inside
   the box through one guide under the top panel, the 12 mm hole and a second guide on the top. Each guide has two
   channels, the cone's marked W and the tweeter's T: W goes on the left as seen from the front, on both. The top
   guide lies lip down, its letters read from behind the speaker; the inside one is the same part turned over, lip up
   against the panel's underside (fit it before the top panel is closed, or reach it through the woofer's hole). Thread
   the cords through both, glue or silicone both lips to the MDF (the cords centre each guide over the hole) and fill
   each guide's pocket with butyl putty round the cords: that seals the box's air at the hole. Leave 0.85 m of each
   cord inside the box, measured from the top's outer face: inside, the cords run down the back wall through both
   braces' Ø16 wire holes to the crossover board on the floor of the bottom compartment (`docs/box-build.md`,
   sections 10.1 and 11). `renders/38_cable_guide_from_above.png` shows the top one.
2. **Pads, with the head still off the box.** (The head's four magnets went in during its print: see "The magnets: one
   pause in the head's print".) Put the seven gel pads in their 1 mm pockets in the head's floor: the bean across the
   front edge, straight side forward (it lies over the baffle); an oval at each front corner, turned along the corner
   cut (over the backing blocks); and an oval by each stud, turned along the box's depth, 30 mm ahead of the stud.
   `renders/09_underside.png` and `10_box_side_from_behind_below.png` show the floor with its pockets and the four stud
   holes. Nothing rests against the box front any more.
3. **Lower the head onto the studs, with the tail off.** The front left stud goes through a round hole (Ø6.4) that sets
   where the head sits; the front right one through a slot 12 mm long across the box, which sets its turn and takes up
   the studs' spacing; the rear two through slots 8 × 16 along the box's depth, which take up drilling errors. The head
   is then placed to about ±0.3 mm fore and aft, with its lower front edge 1 mm in front of the baffle face (a steady
   shadow line) and 1.5 mm above the box top; its faces over the corner cuts stand 1.5 mm off them and touch nothing.
4. **Nuts.** On each stud, on top of the plate and in the open: a rubber washer, a steel washer and an M6 nut. Turn
   them with a 10 mm open-end spanner coming in from the box's side. It has room to swing ±20° at every foot: at the
   front feet the scoops in the bubble's side leave 5.0 mm round the spanner's head, at the rear feet 10.7 mm with the
   cables in place (27.5 mm to the head itself; in a 260 box). The front nuts sit under the belly's overhang and show from
   the side only. Tighten evenly until a 0.5 mm feeler gauge just slides under the floor's lands: each 2 mm pad then stands
   squeezed by 0.5 mm.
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
   on the flanks (72° either side of straight down) and four higher up. Push the tail home by hand first, then
   start all six screws before tightening any. They lean 16° back on their way in, so tightening draws the tail the last bit
   into the socket until the seam closes. Tighten them evenly, crosswise, and stop when the seam is shut: they go into
   plastic. Their heads sit at the bottom of round pockets, Ø9.5 and up to 9.4 deep. A straight 2.5 mm hex driver with a handle up to 30 mm across reaches each one along its axis.
7. **Coax and ring.** Plug the coax in and seat it with its six screws. The ring (`CH_Ring`) then goes on in three
   stages, so that it sits flush and cannot buzz. It lies against the coax's flange, which vibrates with the driver, and
   a ring that touches the flange only here and there chatters against it.
   1. **Dry.** Fit the ring with nothing under it. Its three slots go over the head's three keys one way only, with the
      groove on its rim beside the groove in the head. Press each side in turn and watch the opposite side: it must not
      rock. If it does, look for a blob on its printed back or a screw head standing proud (each head has 0.3 mm in its
      pocket) and put that right. Then lay a steel rule on edge across the seam, from the ring onto the head's flat face
      (8.5 mm wide, to where the front curves back), in three places round the ring. A 0.2 mm feeler gauge must not
      slip under it on either side, and the three places should look alike. If the ring stands proud all round, rub its
      back a few strokes on 240-grit paper laid on glass and try again. A step this small does nothing to the sound (the
      shortest wavelength the coax plays is 17 mm); what the check finds is a ring sitting on something, which shows as
      a larger gap on one side.
   2. **Bed it.** Use neutral-cure silicone (sold for mirrors or electronics; not the kind that smells of vinegar, whose
      acid attacks metal), from a nozzle cut to a small hole. Run a thin bead, about 1 mm, all round the head's ledge,
      the 7 mm strip between the flange's edge and the seam, passing inside the three keys. Add a 40 mm bead on the
      flange midway between each pair of screw heads. Keep it off the flange's inner part, so that the ring's inner edge
      stays free for taking it off. Press the ring home and check it with the rule again straight away (the film lifts
      it about 0.1 mm). Hold it with three strips of masking tape from its face onto the head's face while the silicone
      cures, a day. Silicone that shows in the seam can be trimmed flush with a sharp blade once cured. Fit the
      protector the next day.
   3. **Listen.** Tap round the ring with a fingernail: it should sound dull everywhere. Then play a slow sine sweep
      from 20 Hz to 2 kHz over a minute or so, a little louder than you listen, with your ear close to the ring (REW's
      signal generator, set up as in `../docs/measuring.md`, or any sweep-tone track). A buzz at one pitch means a loose
      spot: press the ring there with a finger, and if the buzz stops, lift the ring and bed it again.

None of this touches the bubble's sealed air except the O-ring seam and the two putty seals in the pipes. The box's
air is sealed at the cable hole by the guides' glued lips and their putty.

**Taking it off:** take the protector off, then the ring. Rest a plastic opening tool (a spudger) on the coax's
clamp ring, the narrow flat ring between the rubber surround and the printed ring, slip its tip under the printed
ring's chamfered inner edge and twist gently; work round until the silicone lets go. Keep the tool off the rubber
surround, and clean the old silicone off both faces before bedding the ring again. Undo the coax's six screws, pull the coax forward and unplug
it. Undo the six seam screws and pull the tail straight back. Draw the cables out of the pipes (take the putty out
first), undo the four nuts from the box's side and lift the head off. The cables stay in the box, through the
guides, whose putty is not disturbed.

**Hardware:**
- Feet: 4 M6 threaded inserts for wood (about 13 mm), M6 threaded rod (4 × about 34 mm), 4 rubber washers (M6, about
  Ø20 × 3), 4 steel washers (DIN 125), 4 M6 nuts (DIN 934); a 10 mm open-end spanner (DIN 3110).
- 7 gel pads, 2 mm thick: one bean (about 95 long, 24 wide at its ends and 17 at its waist, one long side straight) and
  six ovals 32 × 26. The pockets are the pads' outlines plus 0.25 mm; try them on `CH_PadTest`. Both kinds come in one
  AliExpress listing of clear silicone drum dampers (item 1005006132203784; its 16 PCS pack holds 4 beans and 12 ovals;
  or item 1005007010249593, 6 beans and 18 ovals a pack). Measure one bean of the batch before printing: the pockets
  allow only 0.25 mm all round;
  the printed feet use more beans (docs/superpowers/specs/2026-12-25-printed-feet-design.md, section 9).
- Seam: 6 countersunk screws ISO 10642 M4 × 20, 6 self-tapping threaded inserts of the seat's type, M4 inside and M6
  outside, 8 mm long (Ø5 hole, 14 deep; not heat-set inserts, which want a larger hole), each driven 1 mm
  below the centre of its hole's mouth (flush, one side would stand 0.9 mm proud and stop the tail), and one
  O-ring 140 × 132 × 4 (OD × ID × cross-section, the owner's chosen supplier ring), with silicone grease. The screw's length follows from the
  model: it runs 11.9 mm from the top of its head to the spigot, and with the insert sunk 1 mm the insert's thread
  starts about 12.9 mm below the head's top. An M4 × 20 then engages 7.1 mm of the 8 mm insert (12.9 + 8 = 20.9) and
  ends 5.9 mm short of the hole's end. For another insert, take 12.9 mm plus its length, at most 25.5 mm.
- The coax's six low-head M4 screws (NBK SSHS-M4, 14–16 mm; check NBK's drawing before ordering) in M4/M6 inserts,
  neutral-cure silicone for the seat's groove and the ring's bed (step 7); for the ring also masking tape, a steel
  rule, a 0.2 mm feeler gauge and a plastic opening tool to take it off.
- Four Ø20 × 6 magnets (printed into the head) and four Ø20 × 3 magnets (in the protector's feet), axially magnetised,
  N42 or similar; one more of each for `CH_MagnetTest`.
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
     narrowest whole millimetre), and at most 266 (from 267 mm the corner ovals' lands run off the floor; see "How it goes
     on the box").
2. **The slicer check** (not run yet: the slicer waits for the owner's yes to download it). Look at the preview for:
   - **the ribs' support.** The wool holder's five ribs run along the bubble's wall to the socket. Their rear edges, 29 mm
     above the bed, stand on a support that is part of the head's file: five 3 mm plates on the bed, tied by a ring, each
     touching its rib only through six tabs 1.6 × 1.6 mm that cross a 2 mm gap from 27 to 29 mm up
     (`closed_head_print_check.json`, `head.rib_supports`). Check that the slicer prints the tabs as solid pillars and that
     the rear edges bridge the 5.5 to 8.3 mm between them. It is part of the file, so it prints with the slicer's own
     supports off.
   - **the settings:** load `analysis/slicer_check/base.ini`, then `head.ini` or `tail.ini` (each explains its
     numbers). `head.ini` turns supports off; `tail.ini` turns them on, from the build plate only (organic).
   - **supports only where they belong:** under the tail's seam face (a 7 mm ring round the spigot, 28 mm above the
     bed, outside the part). The O-ring groove stays empty without a blocker: its ledge stands over the 2 mm lip, and
     "build plate only" puts no support on the part. The Q head prints without supports (spec 2026-12-24, goal 6; support
     marks on its visible front would count as a failure; ruling R39): the print check finds only the ribs' rear edges,
     on their own printed support, and a few small spots, 2.9 cm² in all (`head.other_overhang_cm2`). Nothing inside
     the bubble needs a support. Bed-only automatic supports could still land on the front's small spots, so `head.ini`
     turns supports off and the head needs no support blocker. If the preview shows a spot that would sag, you may turn
     supports on, from the build plate only. If you do, also add the support blocker the old profile carried, a cylinder
     Ø154 on the socket's axis from the bed to the top of the print (the socket's mouth, Ø143.7 with its lead-in, plus
     5 mm all round, inside the seam face's Ø154.8), so that tree supports cannot grow into the bubble through the socket.
   - **the seam's overhangs:** on the tail, the O-ring groove's rear wall is a flat ledge 2.9 mm wide, 7.4 mm above
     the bed (it prints as a short overhang; a support in the groove would not come out); on the head, the
     screws' seats lean only 29° and print cleanly, but the roof of each Ø9.5 pocket over them may sag a little. Put a
     screw in each pocket before assembly: its head must sit on the seat all round. If not, scrape the pocket's roof.
   - **the tail's thinnest part:** the 2 mm lip in front of the O-ring groove, on the bed (between the spigot's front
     end and the groove).
3. **The test pieces, before the big prints:**
   - `CH_SeamTest` first. Fit the O-ring in it and slide the two rings together. The two parts' print errors add up: a
     bore printed 0.2 mm small with a groove bottom 0.2 mm large gives a fill of 0.86 and a squeeze of 32.5 %, past
     the usual 85 % and 30 %. The test ring shows the real fit. It also tries the lead-in, the inserts (sunk 1 mm),
     the screws and both overhangs above.
   - `CH_SeatTest` with the coax and its inserts: the basket through the Ø113 opening, the six holes over the inserts
     (Ø138, or Ø139 if SICA's product page is right), and whether the flange's 0.5 mm front layer is a gasket to peel
     off; `CH_FootTest` with a stud, the washers, the nut and the spanner;
     `CH_MagnetTest`, printed with its own pause (see "The magnets" under Printing), with a head magnet and a foot
     magnet; `CH_PadTest` with the real bean and an oval in their pockets (the bean's outline was drawn from the
     owner's caliper photos, not traced from the pad).

## Printing

| Part | Stands on | Bed (mm) | Height (mm) | Supports |
|---|---|---|---|---|
| `CH_Head` | its seam face (Y 110), nose up | 360 × 282 | 227.5 | none: `head.ini` turns them off (the ribs' snap-off support is part of the file) |
| `CH_Tail` | its spigot's front end (Y 82), tip up | 155 × 155 | 148.9 | under its seam face only, from the bed (`tail.ini`) |
| `CH_SeamTest` | the head's ring on its seam face, the tail's on its spigot's end | 356 × 189 | 31.0 | under the tail ring's seam face, from the bed (`tail.ini`) |
| `CH_CableGuide` (print two) | its lip, end face up | 56 × 56 | 10.0 | none (`guide.ini`, as the drilling guide) |

All fit the Kobra 3 Max's bed (420 × 420, 500 high). The base plate stands upright with its rear end on the bed. The
print check (`closed_head_print_check.json`) finds no overhang flatter than 45° in the head's or the tail's air, apart
from the ribs' rear edges on their support (6.0 cm², counted apart as `on_support`).

**The magnets: one pause in the head's print** (spec 2026-12-24, section 5). The four Ø20 × 6 magnets that hold the
protector are printed into the head, each in a closed pocket Ø20.5 × 6.3 under the front on the four diagonals (r 94),
with 2.0 to 4.3 mm of plastic over it (`closed_head_report.json`, `magnets`). The four pockets are done at the same
layer, so the print pauses once.

1. **Before the print, sort the poles.** Stack all eight magnets in one column, the four Ø20 × 6 for the head and the
   four Ø20 × 3 for the feet, each pulling the next, and mark every magnet's upper face. A head magnet goes in with its
   marked face up (towards the front); a foot magnet goes into its foot with its marked face away from the head, towards
   the plug. Then put a foot magnet that way into a printed foot (the protector's or the test piece's) and hold each
   head magnet, marked face first, against the foot's face: each must pull, none push.
2. **Add the pause in the slicer** before the first layer above **223.2 mm** (the report's `magnets.pause_above_bed_mm`).
   The head stands nose up on its seam face, Y 110, so a point at model Y lies 110 − Y above the bed: the roofs begin at
   `pause_y` −113.20, 223.20 mm up. PrusaSlicer, OrcaSlicer and Anycubic Slicer Next: in the preview, move the layer slider
   to that layer and add a pause with the "+" on the slider; Cura: Extensions, Post Processing, "Pause at height". The
   pockets are 0.3 mm deeper than the magnets, so a magnet's top lies below the last layer printed before the pause.
   `closed_head_print_check.json` (`head.pause`) shows that nothing else of the head starts an overhang within 0.5 mm
   of that layer.
3. **At the pause,** drop the four head magnets into their pockets, flat and marked face up, check that each lies below
   the printed surface, and resume: the roofs bridge 20.5 mm over them. If a magnet lifts towards the print head (its steel
   parts attract it), hold it down with a drop of glue.
4. **Try it on `CH_MagnetTest` first,** with a pause before the first layer above **28.9 mm** (`magnets.test_piece`). Then
   put a foot magnet and the plug into its foot and pull the foot off the head's piece by hand. The roof's first layer
   goes down 0.3 mm over the magnet at the nozzle's temperature, and plain N grades are rated to 80 °C: if the
   printed-in magnet pulls clearly less than a loose one, use an SH grade (rated to 150 °C) in the head.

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

`CH_BOX_W=251` (or the measured width, 251 to 266) builds for another box width, `CH_BOX_D` for another depth; with
`CH_OUT=closed_head_w251` its files get their own names (they are not tracked).

## Head simulation

The head's effect on the coax's sound, and the box's on the woofer's, by the boundary-element method
(`../analysis/head_bem.py`, bempp-cl and gmsh in the git-ignored environment `../.venv-bem`; spec 2026-12-24, section
9). From `head/` after the build, then from the repository's root:

```bash
"$B" -b closed_head.blend --python analysis/bem_skin.py        # the outer skins: head alone, head on the box (corner cuts)
cd ..
.venv-bem/Scripts/python.exe -I -B analysis/head_bem.py head head_box head_box_mh   # about 70 min (39 + 7 + 25)
python -I -B analysis/smoothness.py --check                     # the built head against the bar: analysis/head_bem/q_check.json
python -I -B analysis/head_gain.py                              # the gains for the crossover model: analysis/head_gain.json
```

**Result (2026-12-25): passed.** The smoothness score (`../analysis/smoothness.py`: the bumps the head leaves in the
listening window, in the directivity and in the off-axis curves once each smooth trend is taken out, as weighted RMS in
dB from 450 Hz to 4.5 kHz, 1-4 kHz counted twice, summed; lower is smoother) of the built head on the box, against the
bar, the 2026-12-24 study's Q with these tips and backs on the box as it is built:

| | Built head | Bar | Allowed |
|---|---|---|---|
| Side | 1.03 | 1.10 | within 0.2 |
| Up | 1.03 | 1.03 | within 0.2 |
| Down | 1.41 | 1.52 | within 0.2 |
| Woofer's box step, largest departure from the study's | 0.43 dB | | 0.5 dB |

The crossover uses the head's gains since the refit of 2026-12-25 (`analysis/system.py`, `USE_HEAD = True`).

## What the files hold

| File | Contents |
|---|---|
| `closed_head_report.json` | everything the build measured and checked: seat, ring, guard, pads, plate, feet and the spanner's room, scoops, cable pipes and their routes, bubble and tail, the seam (O-ring gland, screws, inserts), volume and mass, booleans, drilling guide, test pieces |
| `closed_head_shape_audit.json` | the shape audit: wall thickness, slits, the leak test (the O-ring groove and the four magnet pockets are the only sealed pockets) |
| `closed_head.glb` | the head alone as one 3D file: the head, the tail, the ring and the protector as assembled, one colour each, in metres. It opens in Windows 3D Viewer or any glTF viewer; without stored normals it shows flat facets |
| `closed_head_print_check.json` | each part on the bed: fit, footing, overhangs; where supports go (the tail's seam face; the head needs none); the seam's two named overhangs, the tail's 2 mm lip, the ribs on their snap-off support, the gel pads' pocket walls, and the magnets' pause (its layer, the roofs, and nothing else starting there) |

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
   shape, which runs out into the notch along the face's top edge. (The groove and the notch went with the flower front
   and the magnets' openings from behind, 2026-12-24.)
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
7. **The Q head** (2026-12-24, amended 2026-12-25, `../docs/superpowers/specs/2026-12-24-q-head-design.md`): Claude's
   calls are listed in its "Claude's calls": among them the box front 1 mm behind the flat ring, the round hole, cross
   slot and slots for the studs, the gel pads' places, the petal backs (the arc to 110°, then 45°), and the magnets' seats
   at r 94 on the gaps. The build added these, which you can see or feel (the spec's "Amendments during the build
   (2026-12-25)" records every ruling, R1 to R39):
   - the protector's three key slots go through the ring's flat face (r 78.3 to 81.5, 6.4 mm wide), under the protector
     (R20);
   - the box may be 251 to 266 mm wide: 266.5 builds, 267 is refused, as the corner ovals' lands would run off the floor
     (R25);
   - the woofer guard's side arms sit at ±64° (55° before), so their flanges clear the corner cuts (R33);
   - the bean pad sits 1 mm further back than the spec's table had it: its straight side 4.25 mm behind the box front,
     its area centre at Y −101.49, so its pocket's wall stays out of the layer where the print pauses (R23, R26);
   - the head prints with no supports: `head.ini` turns them off (R39);
   - each scoop over a front foot is trimmed 2 mm short of Q's nose, so Q's surface stays whole (R17, R19);
   - the simulation gate is read both ways (a head scoring more than 0.2 better than the bar would also stop the print
     files), and the woofer's box step is compared on the axis and 30° down, the two points the study compared (R37,
     R35);
   - four new sharp crevices where the lower petal backs meet the plate's top: at (±80.6, −27.2), about 25 mm² each, and
     at (±95.6, −51.6), 18.2 mm² each, gaps under 1 mm wide (`closed_head_shape_audit.json`, `sharp_crevices`).

The coax's cone exit angle (23°) is an estimate. Measure a real SICA 5.5 with a profile gauge before printing, and
rebuild with the measured value.
