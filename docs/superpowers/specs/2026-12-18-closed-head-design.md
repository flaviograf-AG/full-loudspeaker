# Closed flower head on a plain woofer box: design

> **Note of 2026-12-24.** The coax is the SICA 5.5 C 1.5 CP. The 6.5 C 1.5 CP is not an option (owner, 2026-12-24):
> its datasheet, traced curves and comparison, TL v2's head model computed with its cone (`analysis/head_gain.json`)
> and the first flush study (`docs/flush-calculations.md`) have left the repository. Where this dated record mentions
> them, it describes how the design got here; git history keeps the files.

2026-12-18. Status: approved and built (plan `docs/superpowers/plans/2026-12-18-closed-head.md`), revised 2026-12-19
for the SICA 5.5. **Changes the owner asked for on 2026-12-19:** the bolt slots and their feet go outside the bubble,
where they show; the rear cap follows the bubble's shape to its close; the bubble shrinks roughly in proportion, since
the SICA 5.5 needs less air, to make room for the outside feet. Proposed on 2026-12-22 in
`2026-12-22-head-revision-design.md`, approved 2026-12-22 with a rounded tip that stays inside the box's back. Where this document says otherwise, those changes win.

Sources:
- the build plan `passive_3_way_speaker_build_plan.md`;
- the owner's sketches `Untitled24.png` (side, annotated), `Untitled26.png` (side) and `Untitled25.png` (front);
- the flush calculations `docs/flush-calculations.md` and the driver depths `analysis/driver_depths.json`;
- the TL v2 transmission-line project (the folder `printed-transmission-line-speaker` next to this project, commit
  `7afe734`).

The layout the owner approved is drawn in `2026-12-18-closed-head-plain-box.png`, next to this file. Where the
picture and this text differ on a position, the text governs.

**Coordinates** are TL v2's: millimetres, X across, Y along the driver axis with the front at −Y, Z up. The driver
axis is at Z 477.6. "Below the axis" means a distance down from Z 477.6.

## In short

- **The box stays a plain MDF box.** It has a flat top, a vertical baffle and a square edge between them: no
  slope, no bevel and no shelf. The head is reshaped to fit around the box.
- **The box top lies 95 mm below the driver axis,** where the TL v2 head sat on its pipe.
- **The baffle face is at Y −116,** 42 mm behind the flower's front. That is as far forward as it can go: any
  further, and the cut would reach into the back of the flower's edge at the bottom of the lower gap.
- **The woofer sits right under the flower,** its centre 287 mm below the coax's. Its frame clears the flower's
  outline by 3 mm, seen from the front.
- **The voice coils nearly line up.** The woofer's sound starts 5 mm behind the coax's. At the 220 Hz crossover
  that is 1° of phase, which nobody can hear.
- **No glue.** The head rests on six gel pads, four on the box top and two against the baffle. Each pad sits on a
  small raised land. Everywhere else the head stays 1.5 mm off the MDF, so it touches the box only through rubber.
  Four M6 studs in threaded inserts hold it down, with nuts in pockets that open to the sides of the head. It
  comes off by undoing four nuts.
- **The bubble is closed** and ends in a teardrop tail cap. The cap is bolted on with the TL v2 rear joint, which
  gets two more bolts at the bottom. Net air is about 14.3 L, so the coax has a Qtc of 0.57 and rolls off at 74 Hz.
- **One cost:** the face that rests against the baffle points at the print bed when the head prints nose up. It
  needs supports from the bed, about 180 cm² of them, 321 mm tall. Everything else prints as TL v2 does, without
  supports.

## Why

The owner wants the TL v2 flower head as the mid/tweeter part of a passive 3-way speaker. It sits on an MDF box
of about 50 L with an 8" woofer (SB Acoustics SB23NRXS45-4) and two passive radiators. The head has to become a
closed box. The owner wants the two drivers time aligned and the woofer as close to the coax as it can get.
The box must stay a box ("I want the box to remain a box and the flower to adapt around the box").

## Goals

1. A closed, airtight bubble behind the SICA Z004102, ending in a teardrop.
2. The head fits round a plain box: a flat floor rests on the box top, and a flat face rests against the baffle.
3. The woofer sits as close under the flower as it can, with its voice coil as close as possible to the coax's
   in depth.
4. The head stands on gel pads and is held by the studs' tension. It never touches the MDF directly, and it can be
   taken off.
5. The stud holes are drilled through a printed guide. Short slots absorb small drilling errors.
6. Head and tail cap print on the Kobra 3 Max (420 × 420 × 500 mm). The head prints as TL v2's does: nose up, on
   its rear joint face.
7. The wool and the wiring can be reached through the tail, with the head still on the box.

## Not goals

- The box's size, its passive radiators and their tuning. That is the next round, in WinISD.
- The crossover's design. Its place is decided: inside the woofer box.
- Any change to the waveguide, the driver seat, the ring or the driver protector, except the changes the owner's
  switch to the SICA 5.5 brings (revision 2026-12-19).

## What would make it a failure even if it prints

- **The waveguide or the bulb's inner profile changes.** Both are documented acoustic parameters of TL v2: the ES
  curve, the petal outline and its bent edge, the seat, and the `BULB` knots. They are copied, never edited. The
  only change to the bulb is the flat floor the owner asked for.
- **The box changes shape to suit the head.** The box is fixed. The head adapts.
- **Supports inside the bubble.** Nobody could take them out of a closed bubble.
- **Something airtight is pierced.** A stud, a slot or a pocket must not open the sealed air to the outside. The
  box top is pierced only by the owner's two sealed cable holes (section 10).
- **A hard contact between head and box.** Anything but the pads touching the MDF would buzz.

## Decided by the owner (2026-12-18)

- **A plain box.** It has a flat top, a vertical baffle and a square edge. "At most a 45 degree router based
  chamfer at the top edge", and only if the square edge would stand in front of the waveguide surface or if it
  were needed for strength. Neither applies (section 1), so the edge stays square.
- **The flower adapts around the box,** not the other way round.
- **MDF:** 18 mm for every wall, 22 mm for the baffle.
- **The box's position follows the sketches:**
  - its top is where the TL v2 head sat on its pipe;
  - its baffle is right under the bottom petal tips;
  - the woofer is tucked under the flower.
- **The two drivers are time aligned,** and the woofer sits as close to the coax as it can.
- **Gel pads instead of glue** ("much cleaner than gluing"). The pockets are in the printed head, and they leave
  part of each pad's thickness exposed to touch the MDF. The bolts supply the tension.
- **Pads at the top and the front,** "to avoid vibrations all around". The owner asked for 4 on the top, 2 on the
  front and 2 on the bevel. With no bevel, the bevel pads go: **4 on the top, 2 on the baffle.**
- **A small slider stays,** only to absorb bolt-position errors.
- **The bolt holes are drilled through 3D-printed guides.** I read this as one printed drilling guide.
- **The bubble is closed** and ends in a teardrop.
- **The bubble's floor is flat,** for good contact with the box.
- **8 mm of plastic under the bolts** ("8mm on the feet that hold bolts", following the build plan's 8–10 mm pad).
  The rest of the floor stays 6 mm.
- **The head prints in two pieces:** the head, and a tail cap.
- **The padding cage stays whole (2026-12-19):** "internal rockwool holder in bubble serves also as bracing. Do
  not remove" / "you can alter its shape though and should". Where the floor is in the way, the cage changes shape;
  no part of it is left out (section 7).
- **The coax is the SICA 5.5 C 1.5 CP (Z002810) (2026-12-19),** replacing the 6.5 C 1.5 CP: "200 hz easily doable
  with smaller driver. Upper range on smaller one is more even. And: being smaller allows us to go deeper in the
  waveguide curve". What that changes in the head is in the next section.

## Revision 2026-12-19: the SICA 5.5 C 1.5 CP

Drawn in `2026-12-19-coax-5-5-front.png`, next to this file. The sound side is in `docs/sound-design.md`, section 4a.

**What stays.** Everything from the ring's seam outwards and backwards:
- the flower's outline, its petals and their tips, the bent edge, the back of the flare and its ribs;
- the bubble, the floor, the pads, the studs and their pockets, the padding cage, the rear joint, the tail cap and
  the cable bores;
- the box and its position (section 1), and the driver protector at radius 107.

The 5.5's motor is the same as the 6.5's (Ø102 × 34 mm). It is 6 mm shorter (73.5 mm), all of it ahead of the motor.

**What changes, all at the front** (Claude's calls, within the owner's decision):

| | 6.5 (as built) | 5.5 |
|---|---|---|
| Flange | Ø175 × 6.5 | Ø148 × 6.0 (SICA sheet 14/12/23) |
| Recess | Ø176, 6.5 deep | Ø149, 6.0 deep |
| Opening into the bulb | Ø144 for the Ø142 basket | Ø114 for the Ø112 basket |
| Screws | 8 × M4 button heads on Ø164.2, in four pairs | 6 × M4 low-head screws (NBK SSHS-M4, head Ø8 × 1.5, stainless) on Ø138, every 60°, at 30°, 90° … from straight down |
| Inserts | M4 inside, M6 outside, in Ø5.0 holes | the same |
| Waveguide start (frame's top edge) | r 75 | r 61.5 |
| Cone edge, slope | (55, −5), 0.38 (20.8°) | (42.5, −5), tan 23° = 0.4245 (owner, 2026-12-19: "23") |
| Ring | r 75 to the seam at r 95 | r 61.5 to the seam at r 81.5 (the same 20 mm) |
| Driver's front (flange) | Y −122.6 | Y −114.45: 8.15 mm deeper |
| Where the coax's sound starts | Y −74.0, 4.7 mm ahead of the woofer's | Y −71.39 (43.06 behind the flange front, measured on its drawing), 2.8 mm ahead: 0.65° at 220 Hz |
| Baffle face | Y −116.0 | Y −115.26: it follows the flower's lower edge, which moves back 0.78 mm |
| Opening behind the seat | round R 30 to 45°, round into the bulb's first knot | round R 20 to 45°, a 45° line to the bulb's curve (about Y −33), round of 8 mm |

- **The waveguide keeps its formula.** It starts on the cone's line at the frame's top edge and lands flat at the
  petal tips (r 240), as decided on 2026-12-17. The tips stay where they are (`es_profile.LAND_Y`), so the smaller frame
  and the steeper cone let the coax sit 8.15 mm deeper in the curve: the owner's "go deeper". Near the ring the surface
  moves up to 2.0 mm back; at r 160 it moves 0.8 mm, and at the tips not at all.
- **The cone's exit angle is 23° (owner, 2026-12-19).** The 6.5's 20.8° was read off its photograph; the 5.5's cone is a
  third narrower but only a quarter shallower, so scaled it ends steeper (Claude's estimate, 23°). Each degree moves the
  coax about 3 mm, so the real cone's angle is measured with the profile gauge before printing and the head rebuilt with it.
- **The coax's sound now starts 2.8 mm ahead of the woofer's**, against 4.7 mm: 0.65° of phase at 220 Hz. Its sound
  starts 5.6 mm nearer its front (43.06 mm behind the flange, against the 6.5's 48.64), and the 8.15 mm deeper seat more
  than makes up for it.
- **The baffle follows the flower's lower edge** (`layout.baffle_y()`, Claude's call). The edge in the lower gap moves back
  0.78 mm with the curve, so the box's front moves back with it to Y −115.26 and keeps 1.5 mm to the head's front face.
  The front studs and the two front top pads keep their distances to the baffle (40 and 20 mm).
- **The 5.5's cone and frame numbers are estimates.** The 6.5's were read off a photograph. For the 5.5 they are
  the 6.5's, moved by SICA's published sizes:
  - the frame's top edge stays 12.5 mm inside the flange's outer edge;
  - the cone's edge stays 7.5 mm inside the radius of the cone area (Sd 78.5 cm², r 50.0).

  As TL v2 already required, the real driver's frame and cone are measured with a profile gauge before the head or the ring is
  printed. The build stops if the ring would then leave too little plastic over the screws.
- **Low-head M4 screws (the owner's, 2026-12-19: "I can still get shallow m4").** With M4 button heads (ISO 7380,
  Ø7.6 × 2.2) the ring would keep only 1.0 mm of plastic over them, under the 1.2 mm minimum. NBK's SSHS-M4 has a
  head Ø8 × 1.5 (NBK catalogue values, "head height 1.5 mm or less"); in an 8.3 × 1.8 mm pocket it leaves 2.47 mm
  at 23° (1.6 mm at 20.8°).
  - **Length 14 or 16 mm:** the flange is 6.0 mm, so 6 mm screws would not reach the insert; 14 mm puts 8 mm into it.
  - **The Ø8 head, not the small-head SSHS-M4-SD (Ø6):** SICA's sheet gives the flange holes as Ø4.2, its web page
    as Ø5 on Ø139; a Ø6 head would bear on only 0.5 mm round a Ø5 hole. The real driver settles the holes and their
    circle.
  - **Gently:** the low head has a shallow hex socket, and the inserts sit in plastic.
- **The seat opens into the bulb:** a round from the opening, a 45-degree run (the head prints nose up, so the inside
  may widen no faster), and a concave round into the bulb. The opening is 15 mm narrower and the seat 7.7 mm further back,
  so the run meets the bulb's curve only at about Y −33. The plastic between the run and the bulb's front lies inside the
  flower's back and is printed as infill with it (about 160 cm³, some 50 g). A smaller round (R 20 instead of 30) keeps
  that wedge small and still leaves 2.3 mm round the inserts.
- **To check after the build:** the bubble's net air (the seat ring grows, and the driver displaces less), the
  waveguide walls near the ring, the box clearances in section 1, and the magnet pockets' web to the ring's seam,
  which moves 13.5 mm inwards.

## Approaches

### Where the head sits on the box (the owner's choice: a plain box)

1. **A plain box, with the head reshaped around it (chosen).** The box keeps a flat top, a vertical baffle and a
   square edge. The woofer goes right under the flower, and the voice coils line up within 5 mm.
2. **A box with a sloped, bevelled or stepped top-front corner (rejected by the owner).** This was Claude's
   proposal and the build plan's deep 45° bevel. The corner would have been shaped to the flower. The box would
   not stay a box.
3. **The box front level with the flower's front, petals on the box top (rejected by the owner).** This was the
   first draft. It put the woofer 339 mm below the coax, too far away.

### How the closed head prints (the owner's choice: two pieces)

1. **Two pieces (chosen).** The head prints as TL v2's does, nose up on its rear joint face. A separate tail cap
   bolts on behind the bulb with the TL v2 joint. Taking the tail off gives access to the wool.
   The cost is a visible joint ring.
2. **One piece, nose up.** There is no joint, but the head stands 498 mm tall and needs a printed stand around it.
3. **One piece, lying on its floor.** The bubble's roof would need supports inside, which nobody could get out.

### How the face against the baffle gets printed (Claude's call: supports from the bed)

With the head nose up, the face that rests against the baffle points straight down. It is the back of the flower's
lower half, at 321 mm above the bed. In TL v2, a 45° cone behind the flower carried that region. The box now sits
where that cone was.

Shaping that face differently does not avoid supports. A 45° surface can only grow out from something that is
already printed below it. Here that means the floor's front edge and the flower's parts beside the box. From
those, 45° faces reach about 20 mm in before they meet the waveguide's minimum wall. The middle of the face has
nothing under it.

1. **Supports from the bed, under that face only (chosen).** Supports stand on the bed only and stay outside the
   bubble. They come off the face that carries the two front pad lands. The builder picks slicer tree supports,
   or a modelled breakaway support: a thin shell in the box's place, with a 0.2 mm interface gap. The choice
   follows a slicing of the real head in OrcaSlicer, as TL v2 did (`analysis/slicer_check/`, `gcode_stats.py`).
2. **Tilt the head 45° on the bed.** Both box faces would print as 45° overhangs, but every overhang that TL v2
   designed for the nose-up print would change, and the head would no longer fit the bed.
3. **Move the baffle back to where TL v2's cone survives, about Y −65.** The woofer would then sit about 50 mm
   further back. That works against the owner's time alignment.

### How the model gets built (Claude's call: fork TL v2's script)

1. **Fork TL v2's build script into this repository (chosen).**
   - Copy at commit `7afe734`:
     - the build: `build_tl_v2.py`, `es_profile.py`, `ornament.py`;
     - the checks and exports: `analysis/audit_shape.py`, `audit_shape_flood.py`, `audit_tl_v2.py`,
       `print_check.py`, `export_stl.py`, `export_seat_test.py`, `gcode_stats.py` and `slicer_check/`.
   - Delete the body, the rear cap and the amplifier code. Then add the floor, the cut to the box and the tail.
   - Record the source commit at the top of each file.
   - The TL project stays untouched, and the model rebuilds from this repository alone.
2. **Import TL v2's script from its own folder and patch it (rejected).** `build_head()` is tangled with the
   body: it trims towards the pipe and adds the gel-pad seats. Patching another repository's module from outside
   is fragile.
3. **Start from TL v2's head STL and cut it with booleans (rejected).** The waveguide would come second-hand as a
   mesh. The STL also carries the trim towards TL v2's pipe, which has to go.

Licences: TL v2's code is MIT and its design CC BY-SA 4.0, both the owner's. The fork keeps both notices.

## The design

### 1. The box, as the head sees it

| | Value |
|---|---|
| Box top (MDF face) | Z 382.6: 95.0 below the axis |
| Baffle face | Y −116.0: 42 mm behind the flower's front (Y −158), 12 mm behind the bottom petal tips (Y −127.7) |
| Top-front edge | square. A break of up to 3 mm is optional, against chipping |
| MDF | 18 mm for every wall, 22 mm for the baffle |
| Width W | a parameter, set in the next round. Start value 260. The woofer frame (Ø234) needs at least about 250 |
| Depth | at least 321 mm (Y −116 to the joint at Y 205). The tail reaches about Y 330 |

**Why the baffle can go no further forward.**
- Straight below the axis (X 0), the lower gap's bent edge reaches back to Y −122.5 at Z 317.6 (160 below the
  axis). TL v2 makes that edge 5 mm thick (`RIM_T`), so its back is at Y −117.5.
- The head's face towards the baffle stands 1.5 mm off it (section 5): with the baffle at Y −116.0, that face lies
  at Y −117.5, just touching the edge's back. A baffle further forward would cut into the edge.
- At the box top the binding is similar: 5 mm of plastic is left under the ring's ledge (Y −122.6).

**Why the edge needs no chamfer.**
- At its closest (X 0), the square edge is 16 mm behind the waveguide surface, and the ring covers that spot.
  Nothing of the box shows in front of the waveguide.
- The edge carries no load: the head rests on pads, and its inside corner is relieved (section 5).

### 2. Woofer position and timing

| | Value |
|---|---|
| Woofer | SB23NRXS45-4, surface-mounted on the baffle: flange 8.6 mm thick, its back on Y −116.0, its front at Y −124.6 |
| Woofer centre | X 0, Z 190.6: 287 mm below the coax's centre |
| Clearance | its frame (R117) clears the flower's front-view outline by 3 mm, near X ±40. At X 0 the gap is 9 mm |
| Acoustic centres | coax Y −74.0; woofer Y −69.3 (55.3 mm behind its flange front, by Elliott's top-plate rule) |
| Offset | the woofer's sound starts 4.7 mm behind the coax's: 1° of phase at 220 Hz |

The flower's bottom edge hangs 12 mm in front of the baffle face. The two never meet: seen from the front, the
woofer's frame lies wholly below the flower's outline.

### 3. What carries over from TL v2 unchanged

- **The waveguide:** the ES curve, the four-petal outline, the bent edge, and the back of the flare with its ribs,
  wherever the box does not cut it. TL v2's own walls stay as built: 5 mm at the edge, at least 4 mm behind the
  flare (`BACK_WALL_MIN`).
- **The driver seat:** the recess, eight blind holes for M4 inserts, the silicone groove, and the opening round
  into the bulb.
- **The bulb's inner profile** (`BULB`) above the floor, and the 6 mm outer wall at right angles to it.
- **The padding cage:** ribs, bars, hoops, the hooks with their eyes, and the wool holders in the neck, above the
  floor.
- **The ring round the driver** (`TL2_Ring`), and the **driver protector** with its four magnet seats
  (`GUARD_AZ`).
- **The rear joint's parts:**
  - the collar of radius 114, its face at Y 204.9;
  - M5 × 30 button-head bolts at radius 104;
  - the radial nut slots, and the bolt-stack check;
  - the liquid gasket groove, 3.0 × 1.5 mm, in the cap's face.

  Where the bolts sit changes (section 8).
- **The head's ornament stripe.**
- **The test pieces:** the seat ring and the magnet test.

### 4. What goes

- **The trim that followed TL v2's pipe under the head.** The head is built round first, then cut to the box
  (section 5).
- **The three gel-pad seats on the head's underside** (`HEAD_PADS`). Their pads come back as six pads on lands
  (section 6).
- **The body, the rear cap and the amplifier bay** with its board and parts.
- **The ornament's ring and name** on the body's roof. They have no place now (Claude's call).
- **The padding cage's parts below the floor.** Those that crossed it end on the floor. Nothing else of the cage goes
  (owner, 2026-12-19: it also braces the bubble).

### 5. How the head is cut to the box

The head is built whole and round. Then everything inside one block is removed:

| Block | Value |
|---|---|
| Across | X from −(W/2 + 3) to +(W/2 + 3): 3 mm clear of the box's sides |
| Front face | Y −117.5: 1.5 mm in front of the baffle |
| Top face | Z 384.1: 1.5 mm above the box top (93.5 below the axis) |
| Backwards and down | to beyond the head |

**Why 1.5 mm and not the pads' 0.5 mm** (Claude's call). These are large printed faces:
- the floor is about 30 × 23 cm;
- the front face is printed on supports, so it comes off rough.

A few tenths of a millimetre of bow or a support scar would put plastic on the MDF. TL v2 did the same: its head
followed the body 1 mm clear and came closer only at the pad seats.

**Six pad lands.** Each pad sits on a land: the pad's pocket outline plus 3 mm all round, standing 1 mm proud of
the face. A land's face is 0.5 mm off the MDF, the pads' gap. The lands are the only parts of the head that come
closer than 1.5 mm to the box.

This leaves three kinds of flat face on the head:
- **the floor,** on Z 384.1, with four lands on Z 383.1. It faces down onto the box top. Its outline runs from
  Y −117.5 back to about Y 185, and the collar's flat bottom follows from Y 188 to 205. At its widest (Y 33) the
  bulb's part is ±134.6 wide. At the front, the flare's back runs wider than any box; there the floor stops at the
  block's sides;
- **the front contact face,** on Y −117.5, with two lands on Y −116.5. It faces back onto the baffle. It reaches
  from the floor down to the flower's lower edge: about 64 mm tall in the middle, down to Z 294 at the petals. That
  is about 180 cm² with W 260. It is solid, because TL v2's flare is solid between the waveguide and the cone
  behind it;
- **side faces,** on X ±(W/2 + 3). Here the flower's back reaches past the box's sides near the front. These faces
  stand 3 mm off the MDF and never touch it.

**The inside corner** along the box's top-front edge gets a 3 × 3 mm 45° relief. A box edge broken by up to 3 mm
then still fits, and the corner never bears. In print the relief is a 45° face.

**What the cut leaves alone:**
- Every new cut face keeps at least 5 mm of plastic to the waveguide surface. That is the edge's own thickness.
  The tightest spot is the lower gap's edge at X 0 (section 1).
- The seat's insert holes keep at least 8 mm to the floor. They reach no lower than 85 below the axis.
- **The lowest magnet seat (`GUARD_AZ` 200°, X −36.6, Z 377.1)** keeps its pocket. Its access channel now opens
  through the front contact face and the floor's front corner. The magnet is still set in with the head off the
  box, as in TL v2. Pads and studs keep clear of it.

### 6. Gel pads, studs, slots and nut pockets

**The gel pads (owner's decision).** These are TL v2's pads: oval silicone drum dampers, 32 × 25 × 2 mm. They follow
TL v2's pocket rules:
- each pocket is the pad's outline plus 0.25 mm all round, and 1.0 mm deep, in its land;
- so the pad stands 1.0 mm proud of the land;
- tightened, it is squeezed by 0.5 mm (TL v2's `PAD_SQUEEZE`), which leaves the land 0.5 mm off the MDF;
- each pad sits in its pocket on a dot of silicone, so it stays put when the head is lifted.

| Pads | Face | Centre (start values) | Long side |
|---|---|---|---|
| 2, front top | floor | X ±70, Y −96 | across (X) |
| 2, rear top | floor | X ±70, Y 85 | across (X) |
| 2, front | front contact face | X ±70, Z 342.6 (135 below the axis) | across (X) |

Each pocket keeps at least 3 mm of plastic to every slot and nut pocket, and to the magnet seat's channel. Each
land stays inside its face. At X ±50 the left front top pad would cut into the magnet channel, so the front top
pair sits at X ±70.

**Studs and inserts** (Claude's call). The top is a single 18 mm panel, so the plan's carriage bolts trapped in a
second top layer (plan §4.A) are gone.

| | Value |
|---|---|
| Inserts | 4 × M6 screw-in threaded inserts for wood, about 13 mm long, in blind holes from above. Each hole is 15 mm deep at most, which leaves at least 3 mm of MDF. The box stays sealed |
| Studs | M6 threaded rod cut to length, about 34 mm (insert depth + 9.5 + 11), locked into the inserts with thread locker |
| Positions (start values) | front pair X ±95, Y −76, in the solid block ahead of the bubble; rear pair X ±65, Y 125, under the bulb |
| Rules | at least 30 mm from the box's outer side faces, and at least 40 mm behind the baffle face (so the insert lies in the top panel, whichever way the top meets the baffle) |
| Slots in the floor | 8 wide, 16 long, along Y: ±4 mm of play. The stud keeps 1 mm clear of the slot's sides, so it never touches the plastic |
| Under each nut | a rubber washer (M6, about Ø20 × 3, EPDM or neoprene), then a steel washer (DIN 125, Ø12 × 1.6), then the nut |
| Nut | M6 hex nut, DIN 934 (5 mm tall, 10 mm across flats), with medium thread locker |

**Nut pockets.**
- Each pocket opens to the head's nearer side. It is 30 mm along Y and **16 mm tall.** Before the washers and nut
  go on, the stud's tip stands about 11 mm into the pocket. The washers and the nut need room above it to slip
  over it.
- **Below each pocket there are 8 mm of plastic, slotted** (owner's decision): the foot the nut clamps. Above it
  there is a 4 mm roof. At the rear pair, that roof
  is the bubble's air seal.
- So the floor is 28 mm thick at the pockets and 6 mm elsewhere (section 7).
- **The front pair's pockets lie in solid plastic outside the bubble,** at least 6 mm from the bubble's air.
  - With the studs at Y −76 the margin is about 6.4 mm (estimated from the bulb's profile), just above the rule.
  - If the built head measures under 6 mm, the front pockets shorten to 26 mm along Y: still room for the Ø20
    washers, and about 7.6 mm of margin.
  - The bubble widens quickly behind Y −60, so the front studs cannot move further back.
- The rear pair's pockets need bosses inside the bubble. Every face of a boss that points at the bed in print
  leans 45° at most.

**How it goes on.**
1. Screw the studs in, with thread locker. Put the pads in their pockets.
2. Lower the head onto the studs.
3. Push it back until the front pads touch the baffle and squeeze by 0.5 mm. A 0.5 mm feeler gauge should just
   slide between a front land and the baffle.
4. Slide a rubber washer, a steel washer and a nut into each side pocket, and onto the stud.
5. Tighten evenly with a thin 10 mm open-end spanner, until the 0.5 mm feeler just slides under the top lands.

The front pads set where the head sits front to back. The slots only take up the drilling error. The top pads'
grip holds the head against the front pads' small push.

**None of this touches the sealed air.** The slot goes only through the 8 mm under the pocket, the pocket opens to
the outside, and the 4 mm roof seals it. The pad pockets are 1 mm deep, in outside faces.

### 7. The floor

- **Inside, the bubble's floor is at Z 390.1,** 87.5 below the axis. That is level with the bottom of the joint's
  bore, which stays as TL v2 has it.
- The floor is 6 mm thick there, TL v2's wall (`WALL`), from the face on Z 384.1 up to the inner floor. The lands
  add 1 mm, and the pocket bosses add more.
- The driver's basket (radius 71) clears the inner floor by 16 mm.
- The padding cage ends on the inner floor, and so braces it: its ribs, bars and the widest hoop run into the floor
  plate where they meet it.
- **Two of the cage's ten hooks change place (owner, 2026-12-19: alter the holder's shape, never remove part of
  it).** On the bars at 12° and 348° from straight down, the floor comes up to the widest hoop, and their barbs
  would stand in it. Each moves along that hoop, away from the floor on its own side, to the first place where it
  keeps 2.5 mm to the wall and to the ribs and bars. A first build had left them out.

### 8. The rear joint at the floor

The collar (radius 114) reaches below the box top, so the cut gives it a flat bottom on Z 384.1. The tail cap's
flange gets the same flat.

**The bolts move** (Claude's call).
- TL v2 left the bottom 130° of the joint without bolts. It started at 65° from straight down only because its
  U-shaped rear cap blocked the hex key there (`build_tl_v2.py`, at `BOLT_AZ_MIN`). The new tail stays inside
  radius 97, so a key reaches lower.
- Left as it was, the flange's flat bottom would be a free edge about 50 mm below the nearest bolts. The liquid
  gasket holds only while the gap stays under 0.3 mm (Henkel, as TL v2 cites at `GASKET`).
- **New layout:** 9 bolts from 40° to 320° from straight down, 35° apart. TL v2 spaced its bolts 38° apart.
  - At 40°, a nut slot's lowest corner stays 3.5 mm above the flat.
  - The free edge is now only about 14 mm below the nearest bolt.
- The bolt-stack check and the hex-key line check apply to all 9.

**The gasket groove keeps TL v2's own straight run,** 90.5 below the axis (`tl_v2_report.json`,
`chord_from_axis_mm`), which now lies along the bottom.
- Between the bore (87.5 below the axis) and the flat (93.5) that leaves 1.5 mm of plastic on each side of the
  3 mm groove.
- TL v2 shipped 1.25 mm there, and its build refuses anything under 1.0 mm. The bore is not changed.
- At 40° the nearest bolt hole keeps 2.5 mm to the groove, as in TL v2.

### 9. The tail cap

- **Flange:**
  - as TL v2's cap flange: radius 114, 8 mm thick, now with 9 bolt holes at radius 104 (section 8);
  - flat at the bottom like the collar, 1.5 mm off the box top;
  - the gasket groove sits in its face (section 8).
- **Behind the flange,** the tail tapers to a rounded tip. The tip's position is a parameter, about Y 330 to start.
  The final length waits for the box's depth.
- **The outside stays within radius 97 behind the flange,** so a straight 3 mm hex key reaches every bolt head.
- **The underside behind the flange stays at least 2 mm above the box top.** The tail never touches the box; the
  joint holds it.
- **Inside:**
  - a 6 mm wall;
  - it prints on its joint face, tip up, so its inside may lean 45° at most;
  - the inner tip is a cone of 45° half-angle at most.
- **The ornament stripe** carries on along the tail's top.

### 10. Cables

Owner's decisions (2026-12-18): **the crossover sits inside the woofer box,** and the coax cables (14 AWG) reach
it through dedicated holes in the box top. The holes in the head are **in the bulb, towards its back, ahead of the
joint with the cap** (not in the floor, not in the cap).

- **Where (Claude's call, start values):** two oval bores, one in each lower flank of the bulb, at Y 172, 55° either
  side of straight down. That is behind the rear studs' bosses (with the 8 mm feet they end at Y 166, on the inner floor) and ahead of the joint's nut slots
  (from Y 189). Each exits at about X ±84, 35 mm above the floor face, pointing outwards and down.
- **Size:** TL v2's bore, 4.7 × 8.7 mm for a flat 4.0 × 8.0 mm cable (`CABLE_*`), long side along Y, so the bore
  prints with a 2.35 mm round at its top.
- **Inside:** each cable runs from the coax's terminals back along the bubble's wall to its bore, clear of the
  padding cage and the wool holders in the neck.
- **Outside:** each cable drops about 37 mm to a sealed hole in the box top right below it, beside the head's floor
  (about X ±95, Y 172), under the bulb's flank.
- **Seals that can be undone** (Claude's call): non-hardening butyl putty round each cable in the bulb's bore, and a
  grommet with silicone in each box-top hole. The bubble and the box stay airtight.
- **Taking the head off:** take the ring off, undo the coax's 8 screws, pull it forward and unplug its spade
  connectors. Then draw the cables out of the bulb's bores and lift the head off. The cables stay in the box.
- The tail has no holes.

### 11. Sealing

The same three seals as TL v2:
- the bead under the driver's flange;
- the liquid gasket at the joint;
- silicone round the two cables (`docs/sealing.md` §1–3, with its leak test).

The floor, the studs and the pockets add none, since none of them opens the air.

### 12. Drilling guide (printed)

- **Plate:** about 5 mm thick, lying on the box top. Its outline is the floor's, with the pads and the slots marked.
- **Front reference:** a lip hangs down the baffle face, so the guide registers on Y −116, the same plane the front
  pads press on.
- **Centring:** lips on both box sides, sized from W, or notches on the centre line.
- **Guide bores:**
  - four, in bosses 15 mm tall, so the drill stays square;
  - at the stud positions, sized for the chosen insert's pilot hole;
  - each boss height sets a depth stop with a drill collar, so no hole goes deeper than 15 mm.
- The slots in the head take up what the guide doesn't get exactly right.

### 13. Printing

| Part | Lies on | Supports |
|---|---|---|
| Head | rear joint face, waveguide up, as TL v2 | **under the front contact face only** (Approaches), standing on the bed. None inside the bubble; none anywhere else |
| Tail cap | joint face, tip up | on the build plate only, outside |
| Ring, protector, plugs, test pieces | as TL v2 | as TL v2 |
| Drilling guide | its face | off |

- **The head's size as printed** stays within TL v2's 381 × 381 × 363 mm: the cut only removes plastic.
- **The floor and the side faces** stand upright in print and need nothing.
- **The bubble's bore is open to the bed.** With supports switched on, the slicer could stand supports inside it.
  A support blocker over the bore keeps them out (or TL v2's print film).
- **Every new opening a support could reach** gets a blocker or a 0.5 mm film that is pushed through later, as
  TL v2's `NUT_GATE`. That covers each nut pocket and the magnet channel. TL v2 learned that a slicer stands a
  380 mm support tree under every opening it can reach.
- **The nut pockets' roofs** print as bridges of 15 mm or less, or with a 45° peaked top.
- **The support decision rests on slicing the real head in OrcaSlicer,** not on an area estimate.

### 14. Volume, mass and balance

| | Value | Note |
|---|---|---|
| Bubble, net | about 14.3 L | bulb above the inner floor 13.4 L, tail about 1.5 L, less the driver about 0.55 L |
| SICA in it | Qtc 0.57, roll-off 74 Hz | Vas 15.9 L, Qts 0.39, Fs 50.8 Hz. A round bulb with no floor would give 16.0 L, Qtc 0.55, 72 Hz |
| Mass | about 8.5 kg with driver | from the flush calculations; recomputed from the model |
| Centre of gravity | about Y −25 | inside the top pads' pattern (Y −96 to 85), so the head cannot tip |

The flush calculations' seat (box top at the petal tips, front at the flower's front) is superseded by this
layout. So is their timing figure, which also read the woofer's 55.3 mm as measured from its mounting face rather
than its flange front. `analysis/flush_calc.py` and its document get the new seat first.

## What the box must provide

- **A flat top** over the head's whole footprint: from the baffle face back to Y 205, at least 321 mm.
- **A flat baffle face** where the front pads press, from the top edge down to about 60 mm below it.
- **The edge:** square, or broken by up to 3 mm.
- **Inserts:** four M6 inserts in blind holes drilled through the guide.
- **Two sealed cable holes in the top,** beside the head's floor under the bulb's flanks, about X ±95, Y 172
  (section 10).
- **The crossover inside the box,** on a 3D-printed board with feet (designed once its topology is settled).
- **The binding terminals:** two 8 mm holes, low on the back panel.
- **Woofer:** surface-mounted on the baffle, centre 287 mm below the coax's centre.
- **Not needed any more** (changes to the build plan):
  - the deep front bevel (plan §4.B);
  - the backing cleat (plan §3.2);
  - the second top layer for carriage bolts (plan §4.A);
  - glue and the EPDM sheet under the head (plan §2.4, §6 step 4).
- **Hardware list:** 6 gel pads, 4 inserts, 4 studs, 4 rubber washers, 4 steel washers and 4 M6 nuts, in place of
  the fender washers and nylocs. The rear joint needs 9 M5 × 30 bolts and nuts (TL v2's head had 7).

## Checks before the model counts as done

1. **Closed meshes:** every part has 0 non-manifold edges. No boolean falls back.
2. **Waveguide unchanged:** the front surface agrees with `es_profile` and TL v2's `front_y` within 0.05 mm.
   - Rays every 1 mm and every 1°, as in TL v2's audit.
   - Nothing lies in front of that surface.
   - The lower part, which TL v2's head did not need to cut, is checked as well.
3. **The cut:**
   - no head material lies inside the box grown by the clearances (1.5 mm at the top and the baffle, 3 mm at the
     sides), except the six lands, which stop 0.5 mm short;
   - the floor is flat to 0.1 mm on Z 384.1, the front contact face on Y −117.5; each land flat to 0.1 mm on its
     plane (Z 383.1 or Y −116.5);
   - every new cut face keeps at least 5 mm to the waveguide surface;
   - TL v2's own walls are as built: the edge 5 mm, the flare's back at least 4 mm (`BACK_WALL_MIN`);
   - every seat feature keeps 3 mm or more to the cut faces.
4. **Pads:**
   - each pocket is 1.0 mm deep, measured from its land, the way TL v2's `check_pads` measures;
   - each keeps 3 mm or more to the slots, the nut pockets and the magnet channel;
   - each land lies wholly on its face.
5. **Closed bubble:**
   - the leak test (flood fill, as TL v2's `audit_shape.py` and `audit_shape_flood.py`): with the driver opening
     closed and the tail on, the air inside does not reach the outside;
   - a 4-hit ray audit at every cross-section of bubble and tail.
6. **Walls:**
   - the bubble's walls at least 6 mm, by the ray-thickness test, the floor included;
   - 8 mm under and 4 mm over each nut pocket;
   - 6 mm or more between the front pockets and the bubble's air;
   - the joint face solid from the bore to the rim.
7. **Joint:**
   - the groove is one closed loop with 1.0 mm or more of plastic on each side (TL v2's rule; 1.5 by design);
   - each of the 9 nut slots opens to the outside and keeps 3 mm or more to the flat;
   - the bolt-stack check passes;
   - a straight key line behind each bolt head is clear of the tail.
8. **Woofer:** the frame circle (R117 round X 0, Z 190.6) clears the flower's front-view outline by 3 mm or more.
9. **Print:**
   - the head fits nose up, and the tail on its joint face;
   - `print_check.py`, then a slicing in OrcaSlicer (`slicer_check/`, `gcode_stats.py`): the only supports stand
     under the front contact face;
   - nothing inside the bubble faces the bed at more than 45°;
   - every opening a support could reach is blocked.
10. **Recomputed from the model:**
    - mass and centre of gravity, the latter inside the top pads' pattern;
    - the bubble's net volume, with SICA's Qtc and roll-off.
11. **Guide:** its bores line up with the slot centres, and its lip lies on the baffle plane.
12. **Pictures:** side view, front view, centre section and exploded view, compared with the owner's three
    sketches.

## Left to the builder

- **Exact positions of the pads and studs,** within the rules of section 6.
- **The support method** for the front contact face: slicer trees or a modelled breakaway shell, after the
  slicing.
- **Curves:** the tail's profile and its tip radius.
- **The padding cage** where it meets the floor.
- **Hardware:** the insert's make and its pilot hole; a plastic guide bore, or a steel drill bush pressed in.
- **Test pieces (recommended):**
  - a slice of the floor with one slot and one pocket, to try stud, washers, nut and spanner;
  - a corner of the front contact face, printed on supports, to try the support method before printing the
    head.
- How the script is laid out and named, and the names of the output folders.

## Open, for later rounds

- **The box:** its width, depth, height and two passive radiators, tuned in WinISD. This also fixes the tail's
  final length. W is a parameter of the head.
- **Woofer mounting:** surface or flush. Flush-mounted, the frame's outer rim could tuck behind the petals: centre
  about 270 mm below the coax's, its sound about 13 mm behind the coax's.
- **The crossover:** its design (VituixCAD or XSim, from measurements), and where its board and terminals go.
- **The real timing offset,** measured with REW (plan §6, measurement only).

## Claude's calls (for the owner to check)

1. **Supports under the front contact face.** They are the only way to print it nose up against a plain box
   (Approaches).
2. **No chamfer.** The square edge stays 16 mm behind the waveguide surface and carries no load. A break of up to 3
   mm is optional.
3. **The head stays 1.5 mm off the MDF, and only six small lands come to 0.5 mm.** That way a bowed or rough
   printed face can't touch the box. TL v2 did the same.
4. **Threaded inserts and studs** in the single 18 mm top, in place of the plan's carriage bolts under a second
   top layer. The box stays unpierced.
5. **The front pads set where the head sits front to back.** You push the head back against them before
   tightening; the slots only take up drilling error.
6. **Pad and stud start positions** (section 6). The front top pads sit at X ±70 to clear the lowest magnet seat.
   The front studs sit at Y −76 to keep their pockets clear of the bubble.
7. **Rubber washers under the nuts,** and slots 8 mm wide, so the studs never make a hard path past the pads.
8. **Nut pockets 16 mm tall,** so washers and nut can slip over the stud's tip.
9. **The rear joint gets 9 bolts from 40° to 320°** instead of TL v2's 7 from 65° to 295°. This clamps the
   joint's new flat bottom.
10. The tail floats 2 mm above the box. The cables leave the bulb's lower flanks at Y 172 (owner: in the bulb,
    towards the back) and drop into the box top, with seals that can be undone.
11. The head keeps 3 mm from the box's sides and is relieved 3 mm at the box's edge.
12. TL v2's scripts are forked into this repository rather than imported or rebuilt. The TL v2 coordinates are
    kept.
13. Ornament: the stripe stays and continues on the tail. The ring and the name are dropped.

## Prior art checked

- **TL v2's build and check scripts:** reused by forking (the copy list is under Approaches). The head, the
  joint, the cable bores, the sealing, the pad rules, the slicer check and every audit already exist there.
- **Holding the head down:** screw-in threaded inserts for wood with studs, a standard furniture fitting. Chosen
  over carriage bolts, which would pierce the single 18 mm top. Nuts in side pockets copy TL v2's radial nut slots.
- **Supports:** OrcaSlicer's tree supports, support blockers and "on build plate only". TL v2's `NUT_GATE` and
  print-film notes say where slicers misplace supports.
- **The gasket groove and its gap limit:** Henkel, Loctite liquid-gasketing design guide (as cited in TL v2).
- **Acoustic centres:** Elliott, "Acoustic Centre Offset" (ESP), as in the flush calculations.
- **The cut to the box:** a plain boolean difference of a block, in the fork's own pipeline. Nothing new to
  borrow.

## Builder check (2026-12-18), and what changed

A reviewer read the draft as a builder would, against TL v2's source, without the conversation. Each point was
checked against the files before acting on it.

| Point | Outcome |
|---|---|
| Large faces 0.5 mm off the MDF would touch where a print bows or a support scars | Faces now 1.5 mm off; six lands at 0.5 mm (section 5) |
| Shaping the front face could avoid supports | Not taken: 45° faces only grow about 20 mm in from the floor edge and the parts beside the box; the middle still needs support (Approaches) |
| TL v2's bolt angles leave the new flat unclamped, 50 mm from a bolt | 9 bolts from 40° to 320° (section 8) |
| Raising the bore for a 4 mm groove margin conflicts with "the bulb is never edited" | Dropped. TL v2's own straight run gives 1.5 mm, more than TL v2 shipped (section 8) |
| The woofer's 55.3 mm is measured from its flange front | Corrected: the woofer is 4.7 mm behind the coax, not 13.3 (section 2) |
| Front studs at Y −65 put their pockets 1–2 mm from the bubble's air | Moved to Y −76: about 12 mm (section 6) |
| The 6 mm wall rule does not match TL v2's 5 mm edge and 4 mm back walls | Rule now: 5 mm for new cut faces; TL v2's walls as built (sections 1, 5, checks) |
| The copy list missed the check scripts; supports should be judged by slicing | Copy list completed; OrcaSlicer slicing added (Approaches, checks) |
