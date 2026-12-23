# Head: anchored wool holder and tail fins (design, 2026-12-23)

Owner, 2026-12-23: "The internal fins inside the bubble must be well anchored to the wall in order to avoid vibration. There
should be no overhanging parts prone to vibration." Approved the same day: rib ends tied to the wall, solid fins without hooks,
hook tabs joined to the hoop, three thread fins inside the rear cap; and, for the ribs' legs, **snap-off supports**.

## Intent

Nothing inside the bubble or the tail may be a free flap or a long cantilever that can ring. Every piece of the wool holder is
joined along a long edge, and what the print needs only for support is removed after printing.

## What changes

1. **Ribs (5).** Until now each rib left the wall at Y 25 to 32 and ran down a 45-degree knee to a leg on the print bed (Y 82 to
   110). In the finished head that lower part hung from the wall like a flap about 80 mm long. Now each rib follows the wall,
   2 mm into its plastic, back to the socket's front face (Y 82), and runs 2 mm into the thick ring there (to Y 84). Its rear
   edge lies on the plane Y 81, 1 mm ahead of the spigot's end, from the 45-degree inner edge (r 25.6) to r 70.8; a 45-degree
   step then takes it onto the ring's face at r 71.8, so the spigot's front outer corner passes 1 mm from the rib. Nothing of a
   rib lies in the socket's bore. The hub and the inner 45-degree edge stay as they are.
2. **Snap-off support.** The rear edge faces the bed in print, so it stands on a support:
   - five plates in the ribs' planes (3 mm thick, from Y 83 to the bed at Y 110, r 25.6 to 62.5), joined at the bed by a ring
     (r 24.6 to 27.6, 4 mm tall), so the support comes out as one piece;
   - each plate meets its rib only through six tabs (1.6 x 1.6 mm, 0.3 mm into each side) across a 2 mm gap;
   - every tab stands inside the tail's spigot bore (to r 62.5; the bore is r 64.35), so a nub left on a rib after snipping
     meets only air when the tail goes in (review 2026-12-23: with plates to r 66 the outer tab stood 1 mm in front of the
     spigot's end, and a nub over 1 mm would have stopped the tail before the seam closed);
   - after printing: snip the 30 tabs through the joint opening (they sit 28 mm in from the seam face), cutting close to the
     rib, then lift the support out.
   The support is a separate object (`CH_HeadSupport`). The head's print file is the head joined to it (`CH_HeadPrint`); the
   finished head (`CH_Head`: weight, air, 3D model, pictures) never contains it.
3. **Neck fins (5).** The hooked fins become solid fins joined along their whole root: a ramp from the wall to 12 mm above it,
   a short top that follows the wall, and a straight back edge to the wall. No hook, the eye low in the fin.
4. **Hooks (10).** The barbed hooks hanging from the widest hoop become solid gussets in the corner between the hoop and the bar
   they stand at, joined to both (about 20 mm along the bar), each with its thread eye. No barbs.
5. **Hoops.** Unchanged (held at both ends).
6. **Tail fins (3).** Three solid fins with eyes on the tail's inner cone, at 60, 180 and 300 degrees. The tail prints with +Y
   up and its inside leans 28.4 degrees, so the fin's ramp is steeper (43.6 degrees from vertical) and its foot longer.

## Rules every piece keeps

- Printed without supports inside the bubble (faces toward the bed at most 45 degrees from vertical), except the ribs' rear
  edges, which stand on the snap-off support and are bridged between its tabs (spans under 12 mm).
- At least 2.5 mm of plastic round each wool eye (2.0 mm round a gusset's eye, as for the old hooks); every eye open.
- 3 mm between the ribs and every fin and gusset; cable bosses and seam bosses keep their existing clearances.
- The support touches the head only through its tabs (2 mm gap elsewhere), each tab joined to both, and lifts out through
  the socket (r 62.5 < 70.55); a nub as long as the gap keeps 1 mm from the tail as assembled.
- Every fin and gusset is checked fused (probes in its overlaps find the wall, the hoop or the bar), and the tail's fins keep
  3 mm from the seam bosses. The plastic round an eye is measured square to the wall.

## Approaches considered

- **Snap-off support (chosen by the owner).** The holder keeps its shape and every edge is anchored; it costs about 17 cm3 of
  plastic thrown away and 30 snips (snipped, not snapped: PETG does not break cleanly).
- **Open centre, no hub.** No support needed, but the holder changes shape and the wool needs a thread net across the opening.
- **Keep the legs.** Least work, but each leg stays a free flap.

Prior art checked (from the tools' own documentation and this project's earlier builds; no web search in this stretch):
- Slicer supports. PrusaSlicer (the slicer chosen for this build) and OrcaSlicer generate supports automatically, or only
  where the user paints or places a support enforcer; their top Z distance and interface layers leave the same kind of gap as
  here. Rejected: with "build plate only" the supports under the five rear edges would grow as trees 28 mm up inside a 141 mm
  bore, shaped by each slicer's version and settings, and nothing in the build could check their gap or their removal. A
  support modelled in the print file travels with the STL whatever the settings, and the build checks its gap, tabs, bridges,
  clearance to the tail and removal.
- Designed-in breakaway supports (small tabs across an air gap, cut after printing) are a common practice in FDM part design.
  The tab size (1.6 mm, four 0.4 mm lines) and the 2 mm gap are Claude's calls, not taken from a source.
- Gussets joining a plate to two members are standard practice for stiff brackets.
- No library applies: this is geometry in the existing Blender build.
