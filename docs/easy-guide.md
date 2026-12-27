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
2. **The right side is not glued until the very end.** It is your only door to the crossover. (Left and right: as you look at the
   front.)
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
guards, 11 sockets, the drilling templates, the brace guide. **Not the crossover board yet.**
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

Write on every part: its name, "inside", and an arrow to the front. Write **RIGHT, DRY** on the right side.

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
![The side panel](../box/drawings/B06_side.png)

## Step 5. The other holes

Drill them from the drawings, panel by panel (full guide, section 5). Then:

- Press the T-nuts in **from the inside**: 8 for the woofer, 8 for each radiator. A drop of epoxy under each.
- Cut the four windows in each brace with the printed brace guide.
- Glue the corner blocks inside on the bottom, in pairs. Then drill for the feet from below.

## Step 6. Put it together dry

Clamp everything without glue. It must be square, and the braces must slide in without force.

Now drill the screw pilots, and set the **22 threaded inserts** for the right side: 18 in its edges, 4 in the braces' right ends
(full guide, section 6).

## Step 7. Glue, but not the right side

Put packing tape on the right side's edges so that no glue sticks. Then follow the full guide, section 7. The order is:

1. Screw the right side to the bottom, dry. Glue the back and the left side.
2. Lower brace, felt, upper brace, felt. Work upwards while the front is open. Felt goes on the walls, never on the front.
3. Glue the front on.
4. Glue the backing blocks into the two top front corners.
5. Glue the top on, with the printed cable guide already glued under it.
6. After a day, saw the two upper front corners off: 80 along each edge. The right side is still screwed on, so it is cut too.
7. Take the right side off. Seal the last joints and lay the felt on the floor.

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

**Drivers.** Foam tape under the ring, eight M4 x 20 screws each, tightened crosswise until the ring is level with the wood.

- Bolt a **35 g** weight to the back of each radiator first. Without it the bass is wrong.
- Woofer: red (+) terminal at the bottom left, seen from the front.
- The right radiator goes on the right side while that is off.

**Guards.** Snap them on. The woofer can move its full 12 mm and still has 11.9 mm to its guard.

**Head.** Follow [`head/README.md`](../head/README.md). Feed the coax's two cords down into the box.

Stand the speaker up. A level on the front must show 4° leaning back.

## Step 9. Measure, then buy

Connect a temporary pair of wires from the posts. Screw the right side on with its 16 reachable screws, tape its seams, and check for
leaks (full guide, sections 10.2, 10.4 and 8). Then follow [`measuring.md`](measuring.md).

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
| Rw | 1.5 Ω, 50 W | **not on the board**: on the aluminium plate on the front's inner face |

![The board with its parts](../box/renders/board_X_parts.png)

The circuit, with the same values:

![The circuit](../analysis/charts/21_circuit_to_build.png)

1. Put each part on its outline. The board has the names cut into it. These parts have no + or -.
2. Turn the board over. Solder each coloured line of the drawing below. Every line is one connection.
3. **STOP.** Check it with a multimeter against the table in the full guide, 10.1, step 4.

![How to wire the board](../box/drawings/B10_wiring_board.png)

## Step 11. The board into the box

Take the right side off. Screw the resistor plate to the front's inner face, then the board onto its six rubber feet.

![The crossover in its place](../box/renders/assembly_crossover_in_place.png)

| Hole on the board | Goes to |
|---|---|
| IN+ (red), IN- (black) | the red and the black post at the back |
| WOOF+ (red), WOOF- (black) | the woofer's + and - |
| W+, W- | the coax's cone, + and - |
| T+, T- | the coax's tweeter, + and - |
| RW, RW | the resistor on the plate, either way round |

Wire + to + and - to - everywhere. The board says **REVERSED ON PURPOSE** under the coax holes: the swap is already made on the board.
Do not "correct" it.

![Where every wire goes](../box/drawings/B11_wiring_overview.png)

**STOP. Two checks before closing:**

- Multimeter on the red and black posts, amplifier not connected: about **5.1 Ω**. About 3.6 means Rw is bypassed. Near 0 is a short circuit. No
  reading is a loose wire.
- Screw the side on dry. Touch a 1.5 V battery to the posts, + to red: the woofer moves **out**.

## Step 12. Close it

Measure once more and listen quietly (full guide, 10.5). Only when all is right: glue the right side with **slow** epoxy, using its 16
screws (10.6). You cannot reach the crossover after this. Let it cure for a day, check for leaks, fill, sand, seal and paint.

## Using it

- Amplifier: one that is rated into 2 Ω. The speaker is a 4 Ω speaker and falls to 3.3 Ω.
- Music: up to 120 W.
- Test tones: never above **15.5 V** at the posts. A steady tone heats the parts far more than music does.

## What the curves should look like

Predictions with the parts above. Your measurements will differ a little.

| Loudness across the notes | Ohms across the notes |
|---|---|
| ![Response](../analysis/charts/13_response.png) | ![Ohms](../analysis/charts/15_impedance.png) |
