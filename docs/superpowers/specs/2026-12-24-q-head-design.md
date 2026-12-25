# The Q head: a flat ring, a rounded four-petal front cut flush with the box, the woofer moved up, the box's upper corners cut

2026-12-24. Status: **approved by the owner** (2026-12-24, "yes", after the pad layout and the oval's 26 mm width).
Amended 2026-12-25 with the owner's choice for the protector's magnets (printed in, a magnet in each foot; section 5).
Reviewed by a builder check (2026-12-24); its questions are answered here. Next: the build plan.
Supersedes, in `2026-12-18-closed-head-design.md` and `2026-12-22-head-revision-design.md`: the flower and its petals,
the waveguide curve as the head's front, the front contact face and its two baffle pads, where the box front stands
(the baffle face), and the woofer's height. Everything else in those documents stands: the seat, the ring over the
driver's screws, the bubble and its tail, the seam, the wool holder, the cable entries, the base plate, the four feet
and the spanner's room.

This speaker is a passive 3-way: a sealed printed head for the SICA 5.5 coax on an MDF woofer box (SB23CACS45-4) tuned
with two side-firing passive radiators.

Pictures next to this file: `2026-12-24-q-head-pads.png`, the gel pads under the head (section 4), and
`2026-12-24-q-head-on-box.png`, a mock-up, not the build. Top row: the corner cuts from
where the petals meet the box edge (rejected). Bottom row: the owner's corner cuts, 80 x 80 x 80 (chosen), with the head's
underside following them. The head in it is the simulated Q, with its full round petal backs (section 2 changes those).

## In short

- **The front becomes Q.** Round the driver, a flat ring in the plane the waveguide started in. From r 90 the front
  rolls back on a circular arc to an outer radius that runs from 135 mm in the four gaps to **180 mm** at the four petal
  tips (the simulated Q had 195; the owner's choice of 180, 2026-12-24, after the builder check, so the backs close on
  the real bubble ahead of the seam). The tips point left, up, right and down; the gaps sit on the diagonals, over the front studs.
- **Cut flush with the box.** Everything of Q that would sit inside the box is cut away. The box front stands 1 mm
  behind the flat ring's plane, so the head's lower edge shows a steady 1 mm shadow line over the box front instead of a
  random step of the fitting tolerance. The coax stays where it is.
- **Time alignment kept.** The coax does not move. The box front comes 1.26 mm forward, which brings the woofer's acoustic
  centre to 1.55 mm behind the coax's (2.8 mm today).
- **The woofer moves up** from 287 to 232 mm under the coax's axis. Its frame top is then 20 mm under the box top.
- **The box's two upper front corners are cut** at 45 degrees: 80 mm along the top's front edge, 80 mm down the side's
  front edge, 80 mm back along the top's side edge. Each corner gets a glued backing block first. The head's underside
  follows the cuts.
- **Nothing rests against the box front any more.** The two front gel pads go. One front stud sits in a close-fitting
  round hole and the other in a slot across, which locates the head fore and aft; the rear studs keep their slots.
- **Gel pads, the owner's two shapes:** one bean across the front edge, over the baffle; one oval on each corner block,
  along the cut; the four ovals by the studs as today. Every pad sits on a stiff part of the box top, and the pads'
  centre lies under the head's centre of gravity (section 4).
- **The petal backs** close on the bubble no steeper than 45 degrees, so the head still prints nose-up without
  supports. They meet the bubble by Y 89 at the tips, ahead of the seam, and well ahead of all six seam screws, which
  stay where they are.
- **Unchanged:** the coax's place, the bubble's air (5.9 L), the box's height and air (50 L), the braces, the
  radiators, the crossover boards, the heat sink, the feet and the tweeter's height (906 mm).

## Why

Owner, 2026-12-24, on the simulations of the head's front: "shouldn't these results invite us to change the shape of the
flower to move backwards faster from the initial 23 degrees??"; "I meant moving up in frequency for the midrange boost as
well as for the tweeter boost so that the waveguide effect is closer to crossover point"; "evaluate results from a
frequency relevance perspective and dispersion evenness perspective. We want the best acoustic smooth behaviour of all";
"but the least departure from Sica's measurement was never an objective".

Owner, 2026-12-24, on the shape: "what about a 4-petal flower shaped E to F?"; "we need the shallow part to coincide with
the base's front bolts so it is easier to reach them"; "let's go for Q".

Owner, 2026-12-24, on the position: "yes, keep time alignment. With this shape we could also move the woofer closer to
the coaxial which I would argue is convenient"; "I want woofer closer".

Owner, 2026-12-24, after the builder check showed that 195 mm tips cannot close printably on the real bubble ahead of the
seam: "consider that screws are the flat heads that I previously specified"; "Agree with 18cms back petal".

Owner, 2026-12-24, with caliper photos of an oval gel pad (the one the head already uses, 32 x 25) and a bean-shaped
one: "from these two shapes, create locations to place them optimally to avoid vibrations between mdf box and 3d
printed piece".

Owner, 2026-12-24, on the box: "a chamfer like that" (a photo of a cabinet with cut upper corners, from the BoW build
plan on donhighend.de); "on the upper part of the box"; "on both sides obviously"; then a sketch on the mock-up, "Why not
like this?": a 45-degree cut about 80 mm across the top and 80 mm down the side.

What the simulations found (boundary-element runs, scratch study `rim_study/`; scores are the weighted RMS of the
bumps left after removing a smooth trend, 450 Hz to 4.5 kHz, lower is smoother; SICA's own box for scale):

| Front | Alone, sideways | On the box, sideways / up / down |
|---|---|---|
| SICA's box (the bare coax) | 0.49 | |
| Today's flower | 1.47 | mid +2 to +4 dB at 450-1350 Hz |
| Q | 0.79 | 1.14 / 0.97 / 1.61 |
| Q with 180 mm tips and printable backs, on the box as it will be (front 1 mm behind the ring, corner cuts) | | 1.10 / 1.03 / 1.52 |

- A flat ring beats the 23-degree rising ring. How far the petals reach (P, 15-18 cm, against Q, 13.5-19.5 cm) changes
  nothing that matters (within 0.2 dB), so the owner chose the depth that suits the bolts.
- On the box, Q lifts the mid by -0.5 to +1.1 dB at 450-1350 Hz (today's flower +2 to +4 dB), and its directivity to
  the side changes gently (2.1 to 2.9 dB; today 2.7, 4.5, 4.1). The box adds 1 to 1.5 dB at 450 Hz (the wider baffle)
  and widens the mid downwards up to 2 kHz.
- The woofer's own response on the box is unchanged by the move: within 0.4 dB of today's up to 350 Hz.

## Goals

1. The head's front is Q: flat ring, rounded roll-back, the outline from 135 to 180 mm, the tips left, up, right and
   down.
2. The head sits on the box with its lower front flush with the box front, and nothing of it inside the box.
3. The coax's driver front stays at Y -114.4544; the woofer's acoustic centre stays within 3 mm of the coax's.
4. The woofer's centre is 232 mm under the coax's axis.
5. The box's two upper front corners are cut as the owner sketched, without opening the box.
6. The head still prints nose-up on the seam face, without supports, on the Kobra 3 Max (420 x 420 x 500).
7. Everything else on the head and the box keeps working as built: seat, ring, bubble, seam, wool holder, cables,
   protector, feet, spanner's room, braces, radiators, boards.

## Not goals

- The crossover refit. It follows this work, with the final simulation of the built head (section 9).
- Any change to the bubble, its air or its tail.
- Any change to the box's height, depth, width, air or feet.
- A new protector. The present one keeps its hub and arms; its feet move to the new seats and hold a magnet each
  instead of a steel disc (section 5).

## What would make it a failure even if it prints

- The coax moves fore or aft (time alignment lost), or the box front ends up in front of the head's lower edge.
- The head's visible front needs supports in print, or shows support marks.
- A front nut cannot be reached with the 10 mm spanner.
- The head rocks or slides fore and aft on the box.
- A corner cut opens into the box (an air leak).
- The head's sloping faces sit visibly off the cuts, or clash with them.
- The built head measures less smooth than the simulated Q by more than 0.2 in the score (section 9).

## Approaches

**Rework the existing head build (chosen).** Replace only the front: today's flower (the ES curve to r 240, the bent
edge, the petal cones) becomes Q. Everything behind the front stays as built and tested.

**A new head build from scratch (rejected).** It would redo some 4,500 lines of tested parts (the seat, the seam, the
wool holder, the cable routes, the feet) for no gain.

**Keep today's flower code and add Q as an option (rejected).** Two fronts in one build is dead code and confusion. The
owner asked earlier for options that are not taken to be removed ("It just brings confusion", 2026-12-24, on the 6.5).

## The design

### 1. Where things stand (head coordinates, mm: X across, Y towards the back, the listener at -Y, Z up)

| | Today | Q |
|---|---|---|
| Coax axis Z4 | 477.6013 | same |
| Driver front (flange front) | -114.4544 | same, pinned |
| Flat ring's plane (the waveguide's start, 3.07 mm in front of the flange) | -117.5195 | same |
| Box front (baffle face) | -115.2574 | **-116.5195**, 1 mm behind the flat ring |
| Box top | Z4 - 95 | same |
| Woofer centre | Z4 - 287 | **Z4 - 232** |
| Woofer acoustic centre behind the coax's | 2.82 | **1.55** |
| Bubble tip inside the box back | 13.9 | **12.6** |
| Studs | (±100, 0), (±100, 90) | same |

The box keeps its size (260 x 360 x 771) and moves 1.26 mm forward relative to the head. Everything in the box is placed
from its own front (`box/box_layout.py`, Y0 = `layout.BAFFLE_Y`), so it moves with it.

`es_profile.DRIVER_FRONT_Y` is derived today from the petal tips' plane and the curve. It becomes a pinned number,
-114.4544448835993, so that nothing in the new front can move the coax. `layout.baffle_y()` is derived today from the
flower's lower edge. It becomes the flat ring's plane plus 1 mm, `ring_y() + 1.0`, with `ring_y()` the flat ring's
plane (below). Why 1 mm: the head is located to about ±0.3 mm fore and aft (section 4) and shrinks back by up to 0.5 mm
over the 117 mm from the front studs to its front (PETG). An exact flush target would show a random step either way; a
1 mm shadow line is the same everywhere and reads as flush.

### 2. The front: Q

One pure-Python module (no Blender), `head/q_profile.py`, holds the front, so that the build, the audits and the
simulation skin all read one definition. It is copied from the study's `rim_study.profile` and `flower3d.nose`
(scratch), which made the simulated skin.

- **Outline:** `nose(phi) = 135 + 45 * (0.5 + 0.5 * cos(4 * phi))`, phi measured round the axis from +X towards +Z.
  Tips (180) at 0, 90, 180 and 270 degrees, gaps (135) at 45, 135, 225 and 315.
- **The meridian at each phi**, as (r, height towards the listener from the flange front):
  1. the driver's face and the ring over its screws, as today (`es_profile`, r up to R_SEAM 81.5), but **flat** at
     the start height z_s = 3.07 from r 61.5 outwards, not rising;
  2. flat at z_s out to the crest, r 90;
  3. a circular arc that rolls back, centre (90, z_s - rho), rho = nose(phi) - 90, from straight ahead (0 degrees)
     to the widest point (90 degrees, at r = nose(phi), rho behind the ring): the front as simulated;
  4. **the petal back** (owner's choice of 180 mm tips, 2026-12-24): the arc on to 110 degrees, then straight back and
     in at 45 degrees (at most 1 mm in towards the axis per mm back, the steepest the nose-up print takes without
     support) to the bubble's real outside (`bubble.outer_r`). The turn from the arc to the slope (25 degrees) is
     rounded with a radius of 15 mm. The backs meet the bubble at Y -35.6 in the gaps and Y 89.3 at the tips, ahead of
     the seam (Y 110). At the six seam screws' azimuths (18, 27.5 and 30 degrees from a tip) they meet it by Y 20, so
     the flush ISO 10642 screws at Y 104 and their hex-key paths stay as built.
     Why not the full arc as simulated: the study closed it on a stand-in bubble fatter than the real one; on the real
     bubble a smooth back (the arc to 135 degrees, then its tangent) reaches past the seam at the 180 mm tips (Y 115).
     The arc to 110 degrees keeps the turn gentle and closes 20 mm ahead of the seam;
  5. the bubble and the tail behind, as built;
  6. the corner where the petal back meets the bubble rounded as in the study (a Gaussian pass along the profile,
     sigma 4 mm, not within 70 mm of the axis along the profile).
- **The ring over the driver's screws** stays a separate printed part from r 61.5 to 81.5, now flat on its face. Its
  height is **the larger of** z_s (the cone's line at r 61.5) **and 3.0 mm** (the screw pocket's 1.8 plus the 1.2 mm
  cover). With the present estimate z_s = 3.07, so the cover is 1.27 mm. If the measured cone gives less than 3.0, the
  ring stands up to a few tenths proud of the cone's line at r 61.5, a step too small to matter acoustically, and the
  head's front and the box front follow the ring's plane. The measurement is due before printing (TL v2's
  `docs/assembly.md`, "measure the driver").
- **Print:** nose up on the seam face, as today. The ring and the front face up. The arc to 135 degrees and the
  45-degree backs need no support. The floor (the box top's plane) stands vertical. The faces on the corner cuts lean at
  54.7 degrees from level. Footprint about 360 x 274 mm, height about 228 mm.

### 3. Cut flush with the box

- The head is cut by the box's shape grown by the existing gaps: FACE_GAP 1.5 mm above the box top,
  SIDE_GAP 3 mm past the sides (the present `layout.block()`), now **with the two corner cuts** (section 6) taken out of
  the block, also grown by 1.5 mm.
- Under the box top's plane nothing of the head remains, except over the corner cuts. The head's lower front edge then
  stands 1 mm in front of the box front's plane, 1.5 mm above the box top.
- **Over the corner cuts the head keeps what lies above them.** At |x| 50 to 95 near the front this gives two small
  faces 1.5 mm off the cuts (bottom row of the picture). They carry no pads and touch nothing: the corner ovals sit on
  the flat top beside the cuts (section 4).
- The bottom petal's tip (180 mm under the axis) and the lower flanks of the two side petals are cut at the box top. The
  outline crosses the box's top front edge at about x ±96, in the two lower gaps.

### 4. Locating the head

- **The front contact face and its two pads go** (`PADS` front_left, front_right; the lands, the test piece
  `CH_CornerTest` and their checks). The two top front ovals are replaced (below); the four foot pads stay.
- **One round hole, one cross slot, two long slots** (standard fixture practice: the round hole fixes the place, the
  cross slot the turn, the slots take the tolerance). Today all four holes are slots, 8 x 16 along Y, and the front pads
  pressed on the baffle set the head's fore-aft place. Now: front left a round hole Ø6.4 on its M6 stud; front right a
  slot 6.4 wide and 12 long across (along X); the rear pair keep their 8 x 16 slots along Y. The head is then held to
  about ±0.3 mm fore and aft (the hole's play plus the drilling guide's error).
- **The box-top drilling guide (`CH_DrillGuide`) is reworked:** its front and side lips would land on the corner cuts.
- **The gel pads between the head and the box top** (owner, 2026-12-24: "from these two shapes, create locations to
  place them optimally to avoid vibrations between mdf box and 3d printed piece"). Picture: `2026-12-24-q-head-pads.png`.
  - **The shapes,** from the owner's caliper photos: the **oval** is TL v2's pad the head already uses, but **26 mm
    wide** (owner, 2026-12-24: "oval's exact width 26 mm"), not the 25 in `layout.PAD_W`: so `PAD_W` becomes 26 and the
    oval pockets 32.5 x 26.5 (today's 25.5 would not take the pad). Length 32 and thickness 2 stay (`PAD_L`, `PAD_T`). The **bean** is about 95 long, 24 wide at its ends and 17 at its waist, one long side
    straight and the other dipping in, and **2 mm thick** (owner, 2026-12-24: "thickness: 2mm"), like the ovals. So its
    pocket is 1 mm deep (`PAD_POCKET`), it stands 1 mm out, and the head's lands still end 0.5 mm off the MDF when it is
    squeezed. Same thickness and the same gel, so each pad's stiffness goes with its area, which is what the centre of
    gravity check below weighs.
  - **Where (pad centres, head coordinates):**

    | Pad | Centre (x, Y) | Turned | On the box |
    |---|---|---|---|
    | 1 bean | (0, -101.49) as built (R23, R26; first -102.5) | across, straight side forward, 4.25 mm behind the box front (BAFFLE_Y + 4.25, Y -112.27; R23, R26; first 3.25) | over the 22 mm baffle under the top |
    | 2 ovals | (±80.1, -63.5) | long side along the cut, 3.25 mm inside its edge | 76 % over each corner's backing block |
    | 4 ovals | (±100, -30) and (±100, 60) | long side along Y | 30 mm ahead of each stud, as built today |

  - **Why there:**
    - *The pads sit on the stiff parts of the box top.* The top panel moves most in its middle and least where it is
      glued to the walls. The bean lies over the baffle (5 % of the panel's middle motion, first mode), the corner ovals
      over the backing blocks (21 %), the stud ovals over the sides' edge zone (21-33 %). Nothing rests on the open
      middle of the panel.
    - *They carry the head where its weight is.* The front, with the driver (1.7 kg, centre of gravity 44.5 mm behind
      its seat), rests on a bean along the whole front edge and two ovals at the front corners. The head's 8 mm plate
      is supported under its heavy front block, not cantilevered from the studs.
    - *Their centre lies under the head's centre of gravity:* in plan the pads' area centre is 7 mm from it (today's
      head: Y -48.1; the draft's six ovals were 28 mm off). The head then settles evenly and its bounce on the pads
      does not turn into rocking (isolator practice: put the mounts' elastic centre at the centre of gravity, which
      decouples the modes).
    - *They are as far apart as the floor allows,* front to back (the bean at the front edge, the rear ovals by the rear
      studs) and side to side (the corner and stud ovals at |x| 80 to 112). That resists rocking, which the coax's own
      push excites: it acts along the axis, 95 mm above the box top.
    - *Each stud has a pad close to it* (the pad's edge 14 mm from the stud), so the nut's clamp squeezes a pad, not
      the plate.
  - **What pads do and do not do:** they keep the head firm and damped and stop rattles; they do not float it. That is
    wanted: the head holds the coax, and a soft float would let the driver's push rock it. The four studs are the only
    hard link, each with a rubber washer under its nut (as today).
  - **The pockets' outlines** are the pads' own plus 0.25 mm (`PAD_CLEAR`); the bean's is traced from the real pad.
    The test piece gets one bean pocket and one oval pocket, printed and checked against the pads before the head.
- **The base plate is trimmed** to the head's skin and to the corner cuts (it would stand out in front of the rolled-back
  lower edge and over the cuts).

### 5. The protector, the magnets and the marks on the front

Amended 2026-12-25. The 24 December text had the magnets go in from behind, as today. On Q that cannot work: the
rolled-back front is one circle with solid plastic inside it, and a pocket square to the surface from behind heads for
the circle's centre, so it runs into the bubble's wall after 55 to 64 mm at every azimuth (checked on the real bubble,
2026-12-25; picture `2026-12-25-q-head-magnets.png`). Owner, 2026-12-25, shown four ways to hold them: "printed in
because I can use a magnet on the waveguide and another on the feet to compensate for distance".

- **The head's magnets are printed in.** Each Ø20 x 6 magnet sits in a closed pocket inside the head, square to the
  print bed (its axis along the head's axis, Y), so it drops in flat. The print pauses once, at the layer where the
  pockets are complete and their roofs begin; the four magnets go in and the print goes on, bridging the roofs over them.
  Pocket: Ø20.5 (0.25 mm play), 6.3 deep (the magnet plus 0.3 mm under the roof's first layer). Roof: a plane square to
  the axis, **2.0 mm** behind the front surface at its most rearward point over the pocket. Because the front slopes there,
  the plastic over the magnet runs from 2.0 to 4.3 mm.
- **The protector's feet hold a magnet each** instead of a steel disc: Ø20 x 3, behind the foot's lip as the disc was. The
  foot grows by 1 mm (8 to 9) so the lip and the plug stay as built. Each head magnet's outer face is marked with the pole
  that the foot magnets attract, and it goes in with that face towards the front; the assembly notes say to check every
  pair attracts before the print.
- **Seats on the four gaps, at r 94.** The gaps sit on the diagonals (45, 135, 225 and 315 degrees). Q repeats every 90
  degrees, so the four pockets are the same shape at the same height in print: one pause for all four. At r 94 the
  pocket's rim stays 2.25 mm off the ring's seam wall (r 81.5; `MAG_SEAM_WEB` asks 2.0) and the plastic over the magnet
  is 2.0 to 4.3 mm thick; at today's r 107 on the gaps it would be 2.0 to 10.7 mm. The lower pockets' lowest edge stays
  16.8 mm above the floor that rests on the box top; today's lowest seat (20 degrees from straight down, r 107) would
  reach 17 mm below it and be cut away.
- **The protector keeps its hub and arms;** the arms end at the new seats (they get 13 mm shorter) and the feet follow
  the surface there as they do today.
- **The magnet test piece (`CH_MagnetTest`)** becomes one printed-in pocket with the same roof and skin, and one foot with
  its magnet, printed (with the pause) and pull-tested by hand before the head.
- What goes: the access channels from behind, their film over the lowest channel, the mark round its opening, and
  `MAG_ACCESS_CLEAR`.
- The stripe and any other mark that today starts from the flower's edge start from Q's outline at the top tip.

### 6. The box: corner cuts and backing blocks

- **The cut** (owner's sketch): in each upper front corner, the plane through three points on the box's outside: on
  the top's front edge 50 mm from the centre line (80 mm in from the side), on the side's front edge 80 mm under the top,
  and on the top's side edge 80 mm behind the front. It is 45 degrees in every view and 46.2 mm deep at the corner,
  measured square to the cut.
- **It passes 15.2 mm clear of the woofer's frame** (Ø234, centre 137 mm under the box top).
- **It would open the box:** the inside corner (19 mm side, 22 mm baffle, 19 mm top) lies 11.5 mm behind the cut's plane.
  So each upper front inner corner first gets a backing block: two 19 mm MDF squares, 40 x 40, glued together and into
  the corner, against the top, the baffle and the side. After the cut, at least 10 mm of MDF lies behind the cut face
  everywhere, measured square to it (10.4 mm at the block's lower inner corner, 11.5 at its far ends along the two top
  edges). The cut face is a small triangle in the box's stiffest corner and carries nothing; 10 mm is ample there. The owner's floor corner blocks are 60 x 60; up here 60 would reach 7.6 mm over the woofer's cut-out and
  onto its top T-nuts' flanges (|x| 41.9, Ø16). At 40 the block stays 4.5 mm off the cut-out and clear of the T-nuts.
- **Air:** the two blocks take 0.12 L. Net air goes from 50.0 to 49.9 L, inside the box's ±0.3 L rule. The tuning moves
  by under 0.1 Hz. So **the box height stays**, and with it the tweeter at 906 mm.
- How to cut it is the builder's, written into `docs/box-build.md`. The plane meets three panels and cannot be sawn in one
  pass on a table saw. My suggestion: mark the triangle's three lines on the glued box, cut with a pull saw just outside
  them, and flatten to the lines with a sanding block on a straight board.

### 7. The box: the woofer up, the rest where it is

- `WOOFER_Z` = Z4 - 232. The woofer's cut-out (Ø205) then reaches up to 15.5 mm under the top panel's inner face, and its
  top T-nuts sit 16.8 mm under it.
- **The braces, radiators, crossover boards and heat sink stay where they are now.** Today the upper brace is placed
  just under the woofer's cut-out (`upper_brace_top()`), so moving the woofer would pull the brace, the radiators and the
  lower brace up with it. Board W would then sit 47 mm into the brace, and the heat sink would leave the side's top
  section. Instead the upper brace keeps its present height, 303.5 mm under the box top, as a number of its own. The
  woofer's cut-out then ends 64 mm above it. Everything below it is unchanged.
- The boards are still fed in through the woofer's cut-out. Board W's lower feet then sit about 46 mm under the
  cut-out's lower edge, reached at a slant through the opening (`docs/box-build.md`).
- The woofer guard (`box/build_guards.py`) follows the woofer up and is checked against the new head.

### 8. What goes

- The flower's parameters and shape functions that only served the old front: `RIM_LO`, `RIM_HI`, `RIM_BEND_*`,
  `RIM_T`, `RIM_SLOPE`, `rim_r`, `rim_dist`, the bent edge, the petal rib cones as part of the front, `LAND_Y` as a place
  the driver hangs from, the front contact face (`FRONT_Y` as a contact face, `land_plane('front')`), the two front pads
  and their lands, `CH_CornerTest`, `relief_prism` if nothing else needs it.
- `analysis/system.py` `SPACING_M = 0.287`, a typed-in copy: it reads the woofer's height from `head/layout.py` instead.
- `head/analysis/revision_2026_12_22.py` reads the old shape functions. It is a record of the 22 December proposal; it
  either keeps working on frozen copies of what it needs, or is retired with its drawings kept as pictures.

### 9. The final simulation, then the crossover

- **The bar, before building:** the study's skin of the chosen front, with its printable backs on the real bubble, on
  the box as it will be (front 1 mm behind the ring, corner cuts, woofer at 232): scratch `rim_study/flower_real.py`
  (S180, the arc to 110 degrees then 45) and `union_box_cuts.py`, run on 2026-12-24. Its scores are the bar:
  **side 1.10, up 1.03, down 1.52** (Q as simulated on the plain box: 1.14, 0.97, 1.61).
- **The check, after building:** the built head's outer skin (`head/analysis/bem_skin.py`) on the same box, in the same
  solver set-up (`analysis/head_bem.py`: cases head and head_box, and the coax up to 4.5 kHz on the box).
- **Pass:** smoothness within 0.2 of the bar in each direction, and the woofer's box step within 0.5 dB of the study's.
  The bar and the check differ only in the head's details (floor, plate, feet, scoops, guard seats), so a miss is
  traced there. **The check gates the print files:** nothing goes to the printer before it passes.
- The scoring code (scratch `rim_study/rim_system.py`, `rim_box_eval.py`) is copied into `analysis/` first, with its
  own test, so the check runs from the repository.
- Then `analysis/head_gain.py` and the crossover refit (a separate piece of work), with the owner's decisions on the
  woofer's impedance (about 4 ohm, an amplifier rated into 2 ohm).

## Checks before the model counts as done (added to the lists in the earlier designs)

1. The front matches `q_profile` within 0.2 mm at 72 azimuths (sampled on the mesh).
2. The driver front is at Y -114.4544 and the box front 1 mm behind the flat ring (-116.5195 with the present
   estimate). The acoustic offset reports 1.55 mm.
3. Nothing of the head lies inside the box grown by the gaps, including over the corner cuts.
4. The print check finds no face that needs support, other than the wool holder's snap-off support.
5. The head fits the bed (420 x 420 x 500, with the audit's margins).
6. The spanner check passes at both front feet and both rear feet, with the cables in place.
7. The box's `problems()` is empty: net air within 50 ±0.3 L, the woofer's cut-out above the upper brace, the T-nuts
   clear, the boards and the heat sink where they are, the corner cuts 15 mm or more off the woofer's frame, at least
   10 mm of MDF behind every cut face, and the backing blocks 4 mm or more off the woofer's cut-out and T-nuts.
8. The tests in `head/tests`, `analysis/tests` and `box/tests` pass after their pinned numbers are recalibrated (run
   first, record, then assert, per the project's rule). Every changed pin is listed in the plan.
9. The simulation in section 9 passes.
10. The gel pads: every pocket 3 mm or more inside the MDF top's edges (front and cuts), every land on the floor and
    2 mm or more off the stud holes, pockets 2 mm or more apart, and the pads' area centre within 15 mm of the Q
    head's computed centre of gravity in plan (if not, the two corner ovals slide along the cuts, between 14.75 and
    48.25 mm from each cut's front end).
11. The magnets: all four pockets closed (no opening to the outside or the bubble), each roof 2.0 mm (not less) behind
    the front at its most rearward point and 4.5 mm or less at its most forward, the four roofs at one height in print
    (within 0.05 mm), each pocket 2 mm or more from the ring's seam wall and 3 mm or more above the floor.


## Left to the builder

- The bean's pocket outline, traced from the real pad (section 4).
- How `es_profile` is trimmed: it keeps the driver's numbers, the ring's pockets and z_s. Whether the old curve stays
  as a function nothing calls is decided by the dead-code rule: it goes.
- The cut method for the corners, written into `docs/box-build.md` (section 6).
- The drawings, cut list and hole tables (`box/box_drawings.py`), the renders, `head/README.md`, `README.md`,
  `docs/sound-design.md` and `docs/box-build.md`, updated to the new front, the woofer's height and the corner cuts.
- `revision_2026_12_22.py` (section 8).

## Claude's calls (for the owner to check)

1. **The box front 1 mm behind the flat ring** (1.26 mm forward of today): a steady 1 mm shadow line under the head
   instead of a random step; the woofer's acoustic centre 1.55 mm behind the coax's (2.8 today). The coax does not move.
   The bubble's tip stays 12.6 mm inside the box back.
2. **The ring's height: the larger of the cone's line and 3.0 mm** (section 2), so the screws stay covered whatever the
   measured cone gives.
3. **One round hole, one cross slot, two long slots** for the studs (section 4).
4. **The braces, radiators, boards and heat sink stay**, and the upper brace no longer follows the woofer (section 7).
5. **Backing blocks: two 19 mm MDF squares 40 x 40** in each upper front corner (section 6); 60 x 60, like the floor's,
   would reach over the woofer's cut-out.
6. **The box height stays** at the 0.12 L loss (section 6).
7. **The gel pads (owner's shapes, my placement):** the bean across the front over the baffle, an oval on each corner
   block along the cut, the four foot ovals as today; the front-face pads go (section 4). Three beans do not fit along
   the front edge and both cuts (each cut's free length is about 96 mm, a bean 95, and the bean across the front
   takes the corners). Two beans along the cuts with an oval in the front centre fit too, but put the pads' centre
   16 mm behind the head's centre of gravity and need the stud ovals moved behind the front studs.
8. **The final simulation gates the print files,** against a bar run on the box as it will be (section 9).
9. **The petal backs with the owner's 180 mm tips: the arc to 110 degrees, then 45 degrees, the turn rounded at 15 mm**
   (section 2). It closes 20 mm ahead of the seam at the tips; a smooth back would not close before it.
10. **The magnets' seats at r 94 on the four gaps, and a magnet (not a steel disc) in each foot, Ø20 x 3, the foot 1 mm
    deeper** (section 5): one print pause for all four, 2.0 to 4.3 mm of plastic over each head magnet, the lower
    pockets 16.8 mm above the floor.


## Prior art checked

- The front's shape: the project's own boundary-element study (bempp-cl 0.4.2, gmsh), which compared twelve fronts
  against SICA's box; the formulas are copied from it. Published waveguide practice (Geddes: start at the driver's exit
  angle; Keele: mouth size against the frequency where pattern control ends) shaped the candidates. No library makes
  this front.
- The corner cuts and their backing: the BoW build plan the owner pointed to (donhighend.de, "Bauplan-final-WZ"): 19 mm
  walls, a 22 mm baffle, 45-degree cuts backed by a 25 mm strip glued in the inside corner ("30 mm doesn't hurt"). Ours
  is a three-way corner, so the strip becomes a block.
- Locating a part with one round hole pair and one slotted pair: standard fixture practice (a round hole fixes the place,
  the slots take the tolerance).
- Where the gel pads go: vibration-isolator practice, which puts the mounts' elastic centre at the centre of gravity to
  decouple the modes (Harris' Shock and Vibration Handbook; US patents 7883071 and 5890569 state the same), and the
  panel's first mode for where the box top moves least. The pads themselves and their 1 mm pockets are TL v2's, as built
  in this head.
- Everything else reuses the project's tested build (`head/build_closed_head.py`, `box/box_layout.py`).

## Amendments during the build (2026-12-25)

The rulings Claude made while building this design, numbered as the code and the tests cite them ("ruling R23"). One line
each: what was decided and why. Lines marked **[seen]** change something the owner can see or feel, in the speaker, its
print or its checks; the rest are build order, measuring and test details. There is no R14 (the number was not used).
R39 supersedes R38. `head/README.md`, "Decisions this build adds", lists the seen ones for the owner to check.

- **R1.** Task 3 changed only where the box front stands (`baffle_y()`) and added the corner cut's plane; the old front's
  parameters went in Task 4 with their callers, so the old build kept building in between.
- **R2.** Task 4 removed all the old magnet code (pockets from behind, their channels, the film and its mark) and set the
  protector's seats to the spec's r 94 on the four gaps (45, 135, 225, 315 degrees), so the protector sat on Q before its
  printed-in pockets came in Task 5.
- **R3.** The two front pads went with the front contact face in Task 4; Task 6 built the new seven-pad set.
- **R4.** The print files stayed untouched until the final simulation passed (Task 8), with their tests marked as waiting
  for it, because the simulation gates the print files (section 9).
- **R5.** The head was rebuilt once after the woofer moved up and its tests run again, so the woofer guard was checked
  against the new head (section 7).
- **R6.** The ring's height is worked out each time it is asked for, not once when the module loads, so a changed driver
  estimate reaches every caller.
- **R7.** The work was done in place on the branch `q-head`, which the owner approved, not in a separate working copy.
- **R8.** Q's petal back runs on along the bubble past its crease, is rounded there as the study rounded it (section 2,
  item 6), and is cut 16 mm past the crease; so the backs end by Y 106, not Y 95.
- **R9.** The 45-degree print rule is checked only where the back faces the bed in print (its radius falls going back);
  where the radius grows going back there is no overhang.
- **R10.** The crease where the back meets the bubble is found exactly; the spec's Y -35.6 and 89.3 came from the study's
  0.5 mm steps, so the tests allow 0.6 mm against them and the exact values are reported.
- **R11.** The 15 mm rounding trims the 25-degree turn from the arc to the 45-degree line, so the line and the crease stay
  where the spec puts them.
- **R12.** The crease's rounding fades out over 8 mm before the cut: a plain Gaussian left the end up to 0.15 mm inside
  the bubble in the gaps. It differs from the study's rounding by under 0.1 mm, which is nothing acoustically.
- **R13.** The rounded tip's test value is pinned at -72.52 + 0.18 mm (the rounding pulls the arc in by that much),
  within 0.03, measured first and then pinned.
- **R15.** The front's profile is computed with numpy alone, so Blender's own Python runs it and nothing is installed
  into Blender; the results stay within 1e-6 mm of before.
- **R16. [seen]** The Greek-key stripe on the head starts from Q's outline at the top tip (section 5) plus an offset the
  build searches from 18.8 mm up in 0.1 mm steps until the keys pass their spacing check: 21.5 mm as built. The stripe
  lies on Q's back on purpose, so it is left out of the clearance check for the cable pipes, letters, scoops and screws.
- **R17. [seen]** Each scoop over a front foot stops 2 mm short of Q's nose, so Q's surface stays whole and the
  spanner's room (5.0 and 10.69 mm) is unchanged; the other ways would notch each lower petal or leave a thin lip over
  an air slot.
- **R18.** The top front ovals that went with the front pads stayed gone (Task 6 replaced them); the centre of gravity's
  margin and the head's small overhang spots were handed to Task 6 and the final review.
- **R19. [seen]** R17 is built as a trim face along the back (2.2 mm off the bubble, raised to 8.2 mm where it must stay
  at 45 degrees in print) rather than by taking away a grown copy of Q, which would have left a second layer of skin;
  it meets R17's numbers (2.21 mm to Q, spanner room 5.0 and 10.69 mm).
- **R20. [seen]** The protector's three key slots go through the ring's flat face (r 78.3 to 81.5, 6.4 mm wide), against
  the seam between ring and head, under the protector: a blind slot in the 3.065 mm ring would have left a skin about
  0.37 mm thick.
- **R21.** One shell test of the print files waited for Task 8, as R4.
- **R22.** The brief's "nothing else may bridge more than 10 mm" was already untrue before Task 5 (bridges of 34.7 and
  40 mm inside the bubble, which the print check passes); the widest bridge is reported, and only the band round the
  print's pause is kept clear.
- **R23. [seen]** The bean pad's straight side moved from 3.25 to 4.0 mm behind the box front, so its pocket's front wall,
  which faces the bed in print, does not start in the layer where the print pauses for the magnets. R26 corrected it to
  4.25.
- **R24.** The magnet roof's wall is accepted at 1.89 mm measured square to the front at its outer corner (2.003 along Y,
  as the spec measures it), and the magnet test piece's 1.75 mm inner wall at its cut face (the test piece only).
- **R25. [seen]** The head builds for a box 251 to 266 mm wide (the bubble's belly sets the narrowest). At the wide end
  266.5 builds and 267 is refused at once, because the corner ovals' lands would run off the head's floor: the corner
  ovals stay where the spec places them, and sliding them for wider boxes was not built. The box is 260.
- **R26. [seen]** The bean's straight side sits 4.25 mm behind the box front (R23 measured to the side, but the pocket's
  wall stands 0.25 mm ahead of it): the wall is then 0.68 mm clear of the pause, and the bean's area centre lies at
  Y -101.49 (the table in section 4).
- **R27.** The print check's limit for the head's unnamed small overhangs stays 3.5 cm²; the pads' 1 mm walls that face
  the bed are counted on their own (`pad_walls`), so a raised catch-all limit cannot hide the next unnamed overhang.
- **R28.** The corner ovals sit at 45 and 135 degrees with their exact centres (±80.052, -63.486); the spec's
  (±80.1, -63.5) are these rounded.
- **R29.** The magnet pockets are measured along exact axis directions (a cos 90° of 6e-17 is set to 0); a pocket that
  cannot be measured stops the build loudly, not silently.
- **R30.** The upper backing blocks are named `CUT_BLOCKS` in the code (`CORNER_BLOCK` already named the floor's blocks
  under the feet); the drawings and documents say "backing blocks".
- **R31.** A test holds each corner oval at least 70 % over its backing block (the table in section 4: 76 %), so the
  head's pads and the box's blocks cannot drift apart.
- **R32.** The assembly report was rebuilt with the new head and its tightest-gap test recalibrated (it had passed only
  on the old flower head's report); a stale comment went with it.
- **R33. [seen]** The woofer guard's side arms turn from 55 to ±64 degrees, so their flanges clear the corner cuts. A
  flange may come 7.0 mm (7.51 measured) to the cut's edge, a 125-degree MDF edge backed by the glued block, while the
  10 mm rule stays at the square side edge it was written for. The arms rise 26 degrees instead of 35. The box's checks
  now also test the guard's sockets against the woofer's frame and cut-out.
- **R34.** The last task was split: the scorer, the final head and the box's mesh were built and committed first; the
  4 to 6 hour boundary-element run went in the background; then came the check, and the print files only on a pass.
- **R35. [seen]** The woofer's box step is compared as the largest difference over its 16 frequencies on the axis and
  30 degrees down, the two points the study compared: over all 57 points the study's own two fronts differ by up to
  0.39 dB from shape alone, so an all-points limit would test noise.
- **R36.** In the simulation's skin of the head the stud holes are filled (the studs fill them in use), and the mesher's
  rounding of the box's far edges is accepted (0.08 dB at most).
- **R37. [seen]** "Within 0.2" of the bar is read both ways, as section 9 words it: a built head that scored more than 0.2
  better than the bar would also mean the model departs from the studied shape, and would go to the owner with no print
  files, as a miss would. (The built head passed within it: side 1.03, up 1.03, down 1.41 against 1.10, 1.03, 1.52.)
- **R38.** Superseded by R39. `head.ini` was to keep automatic supports from the bed, with a support blocker in the
  bubble, as insurance.
- **R39. [seen]** The head prints with supports off (goal 6, check 4, and the failure list: no support marks on the visible
  front). Automatic supports from the bed could still land on the front's small spots, so `head.ini` turns them off and
  the support blocker goes. If the slicer's preview shows a spot that would sag, the owner may turn supports from the bed
  on.
