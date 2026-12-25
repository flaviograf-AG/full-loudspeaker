# Woofer and radiator guards: short design

2026-12-19. Owner's request, verbatim: "for the woofer and side passive radiators we will use a similar X protector but
with 5 pieces each: 1 X with a holding bulb at the end (like in the image), and 4 round inserts into the mdf. Due to lack
of space, we do a "T" shaped protector for the woofer due to lack of space at the top." Then: "continue independently,
make choices on your own. I am going to sleep". So every choice below not quoted from the owner is **my call**, made
without asking, for the owner to check.

**Amended 2026-12-25:** the woofer guard's side arms are at ±64° from straight up (they rise 26° above horizontal, not
35°), because of the box's upper corner cuts (Q head, ruling R33).

## Intent

Keep fingers and objects off the woofer's cone and the two radiators' cones, with guards that come off by hand (to reach
the drivers) and leave nothing glued. Same family as the coax's printed X guard in the head (thin arms, deep along the
sound), but held by snap-in ball studs in printed sockets pressed into the MDF, like the owner's reference clip
(a B107 ball-stud clip: socket Ø10.5 x 14.6 with a Ø14 flange, slotted Ø6.2 ball on a neck).

## Prior art checked

- **B107 ball-stud clip** (the owner's picture): the model for the shape and size. Buyable; it stays the fallback if the
  printed bulbs prove too weak. Not chosen as the main part because the owner asked for printed inserts.
- **Speaker grille peg-and-cup fasteners** (the usual way to hold a removable grille: a peg on the grille, a cup pressed into
  a hole in the baffle): the same idea; confirms press-fit cups in MDF holes as standard practice.
- **Cantilever snap-fit design** (Bayer/Covestro snap-fit guide: strain = 1.5 t y / L² for a straight prong): used to size
  the split bulb, instead of trying lengths by printing.
- **The head's coax guard** (`head/build_closed_head.py`, `build_guard`): arm section, print orientation (front face on the
  bed) and its overhang check are copied.

## Decisions

| | Woofer (SB23NBACS45-4 / CACS45-4) | Each radiator (SB20PFCR-00) |
|---|---|---|
| Shape | **T**: arms at ±55° from straight up and one straight down (owner: T; angles my call) | **X**: arms at 45°, 135°, 225°, 315° |
| Anchor circle | R 124.5 (frame R 117 + 0.5 + the flange's R 7) | R 116.5 (frame R 109 + 0.5 + 7) |
| Pieces | 1 T + 3 sockets (+1 spare socket = the owner's 5) | 1 X + 4 sockets (the owner's 5) |
| Moving parts, worst case | surround 11.7 mm proud of the baffle at rest (data sheet: 92.4 − 80.7), plus 15 mm travel (my bound: SB publishes only the 13 mm linear p-p) = 26.7 | 15.3 mm proud of the panel at rest (62.7 − 47.4), plus Xmech 11 = 26.3; the added mass bolts on the back (M6 at the rear) |
| Arms' back face | 31 mm in front of the MDF face (4.3 mm margin over the worst case) | 31 mm (4.7 mm margin) |

- **Why the T's side arms rise 35° above horizontal (my call):** level arms would put the anchors at x = ±124.5, and their
  Ø14 flanges would hang over the 260-wide box's edge. Drooping arms would leave the whole top half of the guard
  unsupported. At 35° up the anchors sit at x = ±102, z 262: the hole stays 5 mm clear of where an 18 mm side panel would
  start if the baffle sits between the sides, and the guard stays 18 mm below where the flower hangs in front of the
  baffle (lowest head point there: z 287–318, measured on the head's mesh).
- **Arm section 5 wide × 14 deep (my call):** the coax guard's 4 × 12 bent about 4 mm under 5 kg at 100 mm arms; these
  arms are about 125 mm, so a section twice as stiff keeps the bend about the same. 5 mm across is nothing to sound below
  300 Hz.
- **Socket (printed, flange down on the bed):** flange Ø14 × 1.2 on the MDF face; body Ø9.8 with six crush ribs to Ø10.6,
  12 long, into a **Ø10 hole 13 deep** (18 mm panels keep 5 mm behind it). Throat Ø5.4, a 45° flare out to a Ø7.0 cavity,
  closed by a 45° roof: no supports.
- **Holding bulb (printed with the guard, pointing up):** Ø6.6, split by a 1.6 mm slot into two prongs 13 mm long
  (the neck stands in a bore in the foot, so the prongs are long while the foot still rests on the socket's flange). Its
  underside is a 45° cone that bears on the socket's 45° flare, set 0.2 mm deep, so the prongs stay slightly squeezed
  and pull the foot onto the flange: no rattle. Snap strain 0.75 % in and out (PETG takes about 2 %); the guard comes off
  with the same pull it went on with.
- **Drilling templates (my addition, one per guard type):** a printed ring that hugs the driver's frame edge, with
  drill bushes at the anchors, so the holes land within a few tenths of the bulbs. Drill the woofer's holes with the head
  off (the flower comes within 5 mm of the woofer's frame).
- **Material:** PETG, like the head.

## As built (2026-12-19, `box/build_guards.py`, report `box/guards_report.json`, 19 tests in `box/tests`)

| Part | Size (mm) | Mass (PETG) |
|---|---|---|
| Woofer T | 215 × 207 × 49 | 47 g |
| Radiator X (2 needed) | 176 × 176 × 49 | 58 g each |
| Socket (3 + 1 spare for the woofer, 4 per radiator: 12 in all) | Ø14 × 13 | 1 g each |
| Woofer drilling template | 244 × 255 × 12 | 28 g |
| Radiator drilling template | 228 × 228 × 12 | 28 g |

- Every part prints without supports: no face flatter than 45° above the bed, nothing starting in the air, all closed solids.
- Measured on the models: the arms' back face stays 31.0 mm off the MDF everywhere over the cone; the T comes no nearer
  than 21.8 mm to the head and does not touch it; the woofer's upper holes keep 5.0 mm to the side panels' inner faces
  and their flanges 21 mm to the box's outer edge; the templates' bores sit on the anchors within 0.01 mm.
- Pictures: `box/renders/guard_woofer_front.png`, `guard_woofer_three_quarter.png`, `guard_radiator_three_quarter.png`,
  `guard_bulb_in_socket_section.png` (a cut through a bulb seated in its socket in the MDF).
- STL files: `box/print/BX_*.stl`, each turned as it prints (guards front face down, sockets flange down, templates flat).

## Left open

- Where the radiators sit on the side panels: the box design. The X needs ±90 mm round the radiator's centre.
- Whether the baffle covers the side panels' front edges or sits between them: the T works either way.
- The woofer's real cone travel: if SB gives an Xmech above 15 mm, the standoff grows to match.
