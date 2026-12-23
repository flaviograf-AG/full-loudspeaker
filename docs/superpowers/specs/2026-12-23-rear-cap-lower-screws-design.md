# Rear cap held at the bottom, the bottom magnet opening marked, the head as a 3D file (short design)

Date: 2026-12-23. Status: approved by the owner ("yes, go ahead", 2026-12-23, to the design as put in the conversation).

## Why

Owner, 2026-12-23: "The rear bubble cap seems to have nut pockets at the top but nothing to hold it straight towards
its bottom part." The four seam screws sit at ±117.5° and ±150° from straight down, all on the upper flanks. The
spigot's 0.2 mm radial play over its 28 mm length lets the tail tilt up to about 0.8° (2 × 0.2 / 28 rad), so with only
the upper screws tight the bottom of the seam can open by up to about 2 mm (2 × 77.4 mm, the seam's outer radius,
× 0.0143 rad = 2.2 mm). That is an upper bound: it pivots on the seam's top edge and ignores what the upper screws
themselves restrain; a free rock about the middle bears on only 23 mm of the bore (less its lead-in) and gives about
1.0°. The O-ring seals against the socket's wall, so the seal holds; the risk is a visible gap and a tail that can
rock. (Claude's earlier figure of 0.4° was wrong: corrected here.) The screws sit square to the bubble's taper, so
they locate the tail and stop it rocking but cannot draw it home: the tail is pushed fully home before they are
tightened (final review, 2026-12-23).

Owner, same day: "gel pads for the front facing waveguide, where are the place holders? can't see them. Also: can't
see one of the tubes connecting to the waveguide magnets at the bottom. I need a 3d model of the head alone too."
All eight pad pockets and all four magnet channels exist; the front pads and the bottom channel's opening are on the
face that rests against the box's front, which no picture showed, and the bottom channel's opening is closed flush by
its 0.5 mm print film. The owner accepted a recessed mark round that opening and a 3D file of the head.

## Approaches (put to the owner)

- **A: two more screws low on the flanks** (chosen by the owner: "decision: two more screws low on the flanks").
- B: a bayonet twist-lock at the spigot's end. More parts of the seam change; no screws show low.
- C: a tilt-in hook at the bottom. Dropped: the spigot's fit allows no tilt.

## The design

1. **Two more seam screws** at ±72° from straight down, at the same Y (104), of the same kind (ISO 10642 M4 × 20,
   flush, square to the surface) in the same inserts and bosses. ±72° lies midway between the cage's ribs (±36°,
   ±108°) and 17° beyond the cable pipes (±55°), whose bosses end 8.5 mm ahead of the screws' Y. Every per-screw check
   the build already runs applies to them unchanged.
2. **The largest stretch of seam between neighbouring screws** is reported, with a limit of 150° (Claude's call:
   over 180° a whole half of the seam would have no screw; 150° leaves margin). The old layout leaves 235° across the
   bottom; the new one 144°.
3. **A hex key reaches each screw:** a straight 4 mm wide tool along each screw's axis, 100 mm out from its head
   (Claude's call: a straight 2.5 mm hex driver; an ISO 2936 key's long arm is 56 mm), clear of the head, the tail, the
   box and the cables' routes. The driver's handle too: 15 mm round the axis from 75 mm out to 200 mm (a Ø30 handle;
   added at the final review). Where nothing at all is met within 200 mm the report says so (`key_open`) instead of
   giving the ray's limit as a distance.
4. **The bottom magnet opening is marked:** a groove 1.2 mm wide and 0.6 mm deep, cut into the contact face round the
   film at 1.5 mm from the opening's edge. The face's top edge is where the cut's 45° notch begins, 1.0 mm under the
   floor's plane, and the opening's top lies only 0.7 mm under it, so the groove runs out into the notch at its two
   upper ends and reads as a horseshoe open upwards (Claude's call). (Until the final review it stopped 1.5 mm under
   the floor's plane, measured from the wrong edge, and left a 0.5 mm sliver at each end.) It keeps 2 mm or more
   from the front pads' lands. A 1.2 mm groove bridges in print, on the face that prints on supports.
5. **The head as a 3D file:** `head/closed_head.glb`, written by a new step after the build: the head, tail, ring and
   protector as assembled, one colour each, in metres, without stored normals (11 MB instead of 37 MB; it shows flat
   facets). It opens in Windows 3D Viewer. A picture of the face that rests on the box (pads, the marked opening)
   joins the renders.

Everything that follows from these rebuilds with them: the seam test ring, the parts' weight, the print files, the
pictures, the README.

## Left to the builder

The exact report keys, the groove's check method, where in the build each step runs.
