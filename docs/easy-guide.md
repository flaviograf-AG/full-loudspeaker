# The easy guide: building one speaker, step by step

Plain words, pictures, one step at a time. Build two for a pair: the second is the same, not a mirror image.

**Nobody has built this speaker yet.** Every size here comes from the same computer model as the drawings, and a test compares them. The
sound figures are predictions. So wherever you see **STOP**, check the real part in your hand before you go on.

This guide gives the main sizes and the order. Each step names the section of the [full guide](box-build.md) that has every
hole and the reasons. Drill from the [drawings](../box/drawings/box_drawings.pdf), never from a picture.

![The speaker](../box/renders/assembly_front_three_quarter.png)

## What you are building

- An MDF box, 260 wide, 360 deep, 774 tall (all sizes in mm). It leans back 4°, because the front feet are taller.
- One bass driver (**woofer**) in front: SB Acoustics SB23MFCL45-4.
- Two **radiators**, one on each side: SB Acoustics SB20PFCR-00. They have no wires. The woofer's air pushes them.
- One **coax** in the printed head on top: SICA 5.5 C 1.5 CP. It is two speakers in one, a mid and a tweeter.
- A **crossover** inside, on the floor: 12 parts that send each driver its own notes.

Woofer and radiators are **flush**: the metal ring is level with the wood. The rubber behind the guard stands out a little, and should.

## Four rules

1. **Buy the crossover parts last.** Build the box, measure it, then get the final list. The values may change.
2. **The hatch is your door to the crossover.** It is a lid low in the right side, held by ten screws. Everything else is glued. (Left and
   right: as you look at the front.)
3. **Wear a dust mask** for every cut, and extract the dust.
4. **Try every new hole in a scrap first.**

## Step 1. Measure what you bought

**STOP. Do this before cutting or printing.**

| Measure | The model expects | If yours differs |
|---|---|---|
| your MDF, in several places | 19 and 22 thick | the sizes must be recalculated (full guide, 4) |
| woofer ring | Ø234.25, 8.5 thick | change the recess to fit |
| radiator ring | Ø218, 6.5 thick | change the recess to fit |
| one gel pad | 95 x 24 x 2 | the feet must be changed (full guide, 12) |
| that pad after a night under 4 kg | loses less than 0.5 | the feet must be changed (full guide, 12) |
| the coax's cone angle | 23° | the head must be changed (head/README) |

## Step 2. Print

Print the small test pieces and **one back foot** first. When they fit, print the rest in PETG: the head and its parts, four feet, three
guards, 11 sockets, the drilling templates, the brace guide, the two hatch guides. **Not the crossover board yet.**
Details: [`head/README.md`](../head/README.md) and the full guide, section 2.

## Step 3. Cut the wood

For one box:

| Part | How many | Size | Thick |
|---|---|---|---|
| top, bottom | 2 | 260 x 360 | 19 |
| front (baffle) | 1 | 260 x 736 | 22 |
| back | 1 | 260 x 736 | 19 |
| sides | 2 | 319 x 736 | 19 |
| braces | 2 | 222 x 319 | 19 |
| corner blocks | 8 | 60 x 60 | 19 |
| backing blocks | 4 | 40 x 40 | 19 |
| hatch lid | 1 | 289 x 183 | 19 |

Write on every part: its name, "inside", and an arrow to the front. Cut the hatch lid last, to fit its recess (step 5).

## Step 4. The big round holes

**Always the shallow recess first, then the hole through it.** After the hole, the centre for your circle jig is gone.

| | Recess for the ring | Hole through |
|---|---|---|
| woofer, in the front | Ø235, 10 deep | Ø205 |
| radiator, in the **outer** face of each side | Ø219, 8 deep | Ø190 |

- Woofer centre: 130 from the left edge, 618 from the bottom edge of the front.
- Radiator centre: 159.5 from the front edge, 321.5 from the bottom edge of the side.
- The woofer's recess leaves only **0.5 mm** of wood at the top edge. Clamp a scrap tight against that edge before routing.
- **STOP.** In a scrap, lay the real ring on a piece of squeezed foam tape in a test recess. The ring must be level with the wood.

![The front panel](../box/drawings/B04_baffle.png)
![The left side](../box/drawings/B06_side_left.png)

## Step 5. The other holes

Drill them from the drawings, panel by panel (full guide, section 5). Then:

- Press the T-nuts in **from the inside**: 8 for the woofer, 8 for each radiator. A drop of epoxy under each.
- Cut the four windows in each brace with the printed brace guide.
- Glue the corner blocks inside on the bottom, in pairs. Then drill for the feet from below.
- Set these threaded inserts now: 6 small M3 ones for the crossover board's feet (4 in the corner blocks, 2 in the floor), 4 for the
  resistor's heat sink (inside the front) and about 12 for the cable ties. Later no drill reaches them.

**The hatch, in the right side only.** Do a trial in a scrap first. The two printed guides steer the router:

1. Tape the big guide on the outside of the panel, FRONT at the front. Rout the recess: 290 x 184, 8 deep. **Rout only a band 25 wide along
   the guide and leave the middle standing**, with a 10 mm packer on it, or the router tips in.
2. Put the printed ring into that band. Cut the opening through: 258 x 152. A ledge stays all round.
3. Drill ten holes in the ledge and turn in ten M4 inserts from outside. Close their inner ends with tape and
   epoxy, sanded level, or air leaks through.
4. Make the lid: cut its edge back so that the middle drops into the opening and the thin lip rests on the ledge. Drill its ten
   holes. Soak them with thin superglue, because the wood under the screw heads is only 4 thick.

![The right side with the hatch](../box/drawings/B06r_side_right.png)
![The hatch lid](../box/drawings/B06l_hatch_lid.png)

## Step 6. Put it together dry

Clamp everything without glue. It must be square, and the braces must slide in without force.

Now drill the screw pilots, 35 deep. **The seven beside the hatch are only 20 deep** and take shorter screws (4.0 x 40). Ring them with a
pencil: a long screw would come out in the opening (full guide, section 6).

## Step 7. Glue

Follow the full guide, section 7. The order is:

1. Glue the back, the left side and the right side onto the bottom.
2. Lower brace, felt, upper brace, felt. Work upwards while the front is open. Felt goes on the walls and the floor, never on the front, and
   none round the hatch.
3. Glue the front on.
4. Glue the backing blocks into the two top front corners.
5. Glue the top on, with the printed cable guide already glued under it.
6. After a day, saw the two upper front corners off: 80 along each edge.
7. Seal the last joints through the hatch and the round holes. Stick foam tape on the hatch's ledge, all the way round.

## Step 8. Feet, drivers, guards, head

**First drill the holes for the guard sockets**, while the recesses are still empty. The lip of the printed template drops into the
recess. Pointer up. Drill Ø10, 13 deep into the wood. Glue the sockets in.

**Feet.** Turn the box upside down on a blanket. Read the letters on each foot (as seen from the front):

| Foot | Height | Bolt |
|---|---|---|
| FL, FR (front) | 35.5 | M8 x 50 |
| BL, BR (back) | 14.8 | M8 x 30 with a **low head** (DIN 7984) |

Tighten to 1.5 Nm, no more. The back feet stick out 10 past the sides at the top. That is right.

![The feet](../box/renders/feet.png)

**Temporary wires.** Before the drivers go in, run a red and a black wire from the posts up through the braces' wire holes to the woofer's
hole (full guide, 10.2).

**Drivers.** Foam tape under the ring, eight M4 x 20 screws each, tightened crosswise until the ring is level with the wood.

- Bolt a **35 g** weight to the back of each radiator first. Without it the bass is wrong.
- Woofer: red (+) terminal at the bottom left, seen from the front.

**Guards.** Snap them on. The woofer can move its full 12 mm and still has 11.9 mm to its guard.

**Head.** Follow [`head/README.md`](../head/README.md). Feed the coax's two cords down into the box.

Stand the speaker up. A level on the front must show 4° leaning back.

## Step 9. Measure, then buy

Screw the hatch lid on: start all ten screws by hand, then tighten crosswise until the
lid is level with the side, and stop. Check for leaks (full guide, sections 10.2, 10.4 and 8). Then follow [`measuring.md`](measuring.md).

**STOP. Now the crossover is recalculated for your real speaker.** Buy only what that new list says, and print the board made for it.

## Step 10. The crossover

These are today's values. **The new list from step 9 wins over this table and these pictures.**

| On the board | Value | What it is |
|---|---|---|
| L1 | 5.6 mH | the big coil with iron ends |
| L2 | 10 mH | the big coil without iron |
| L3 | 1.5 mH | small coil |
| L4 | 0.12 mH | small coil |
| C1 | 330 µF | capacitor |
| C2 | 39 µF | capacitor |
| C3 | 3.3 µF | capacitor |
| C4 | 1.8 µF | capacitor |
| C5 | 12 µF | capacitor |
| Rm | 6.2 Ω | white resistor, 6 mm off the board |
| Rt | 7.5 Ω | white resistor, 6 mm off the board |
| Rw | 1.5 Ω, 50 W | **not on the board**: on the finned heat sink on the front's inner face |

![The board with its parts](../box/renders/board_X_parts.png)

The circuit, with the same values:

![The circuit](../analysis/charts/21_circuit_to_build.png)

1. Put each part on its outline. The board has the names cut into it. These parts have no + or -.
2. Turn the board over. Solder each coloured line of the drawing below. Every line is one connection.
3. **STOP.** Check it with a multimeter against the table in the full guide, 10.1, step 4.

![How to wire the board](../box/drawings/B10_wiring_board.png)

## Step 11. The board into the box

Take the hatch lid, the woofer and the right radiator off; the round holes let you reach the wires. Screw the resistor onto the flat side of its
heat sink, with thermal paste. Screw the heat sink to the front's inner face, fins against the wood and running up and down, then slide the board in level through the hatch, with
only 4 to spare at each end, and screw it onto its six rubber feet.

![The hatch open](../box/renders/assembly_hatch_open.png)

![The crossover in its place](../box/renders/assembly_crossover_in_place.png)

| Hole on the board | Goes to |
|---|---|
| IN+ (red), IN- (black) | the red and the black post at the back |
| WOOF+ (red), WOOF- (black) | the woofer's + and - |
| W+, W- | the coax's cone, + and - |
| T+, T- | the coax's tweeter, + and - |
| RW, RW | the resistor on the heat sink, either way round |

Wire + to + and - to - everywhere. The board says **REVERSED ON PURPOSE** under the coax holes: the swap is already made on the board.
Do not "correct" it.

![Where every wire goes](../box/drawings/B11_wiring_overview.png)

**STOP. Two checks before closing:**

- Multimeter on the red and black posts, amplifier not connected: about **5.1 Ω**. About 3.6 means Rw is bypassed. Near 0 is a short circuit. No
  reading is a loose wire.
- Put the woofer, the radiator and the lid back. Touch a 1.5 V battery to the posts, + to red: the woofer moves **out**.

## Step 12. Finish it

Measure once more and listen quietly (full guide, 10.5). If something is wrong, take the lid off and look. When all is right, fill, sand,
seal and paint (10.6). Keep paint off the hatch's ledge and foam. Put everything back and check for leaks once more.

You can open the hatch again at any time. If the foam stays flat, replace it.

## Using it

- Amplifier: one that is rated into 2 Ω. The speaker is a 4 Ω speaker and falls to 3.3 Ω.
- Music: up to 120 W.
- Test tones: never above **15.5 V** at the posts. A steady tone heats the parts far more than music does.

## What the curves should look like

Predictions with the parts above. Your measurements will differ a little.

| Loudness across the notes | Ohms across the notes |
|---|---|
| ![Response](../analysis/charts/13_response.png) | ![Ohms](../analysis/charts/15_impedance.png) |
