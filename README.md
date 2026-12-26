# Passive 3-way loudspeaker with a printed four-petal head

A floor-standing passive speaker for a do-it-yourself build. An 8" woofer and two passive radiators play the bass
from a 50 L MDF box. A 5.5" coaxial driver plays the mid and the treble from a sealed, 3D-printed head with a rounded
four-petal front (the "Q" front), which sits on top of the box. Everything needed to build it is here: the print
files, dimensioned drawings and a step-by-step guide for the box, the crossover with stocked parts, the printed
crossover boards, and the scripts that designed and checked it all.

**Status: designed and checked in software, not yet built or measured.** Every figure below is a prediction from
the makers' published data and measurement files. The crossover is meant to be confirmed, and probably touched up,
by measuring the built speaker.

[![The whole speaker](box/renders/assembly_front_three_quarter.png)](box/assembly.stl)

**Turn it in 3D:** click the picture, or open [`box/assembly.stl`](box/assembly.stl). GitHub shows it in its 3D viewer: drag to
turn, scroll to zoom. It shows the outside in one colour.

## At a glance

| | |
|---|---|
| Type | passive 3-way: woofer with two passive radiators in an MDF box; coaxial mid/tweeter in a sealed printed head |
| Drivers | woofer **SB Acoustics SB23CACS45-4** (8", ceramic cone); 2 x passive radiator **SB Acoustics SB20PFCR-00**, 35 g added to each; coax **SICA 5.5 C 1.5 CP** (Z002810) |
| Crossover | 219 Hz (woofer to mid) and 3.1 kHz (mid to tweeter, held above SICA's 3 kHz minimum); 14 stocked parts, one per position, on two printed boards, with an impedance-compensation network across the woofer |
| Bass | box tuned to 29.6 Hz: 3 dB down at 32 Hz, 6 dB down at 28 Hz (free field) |
| Response | as modelled, the listening window (0-30°) stays within about 2 dB of its level from 60 Hz to 15 kHz; what the model can't know is under Open points |
| Sensitivity | about 85 dB at 2.83 V, 1 m |
| Impedance | 4 Ω nominal, lowest 3.1 Ω at 27 Hz: use an amplifier rated into 2 Ω |
| Loudest clean sine | 95 dB at 40 Hz and 101 dB at 80 Hz at 1 m in free field (about 6 dB more against a wall); above about 150 Hz a 200 W amplifier clips first |
| Box | 260 wide x 360 deep x 771 tall, 19 mm MDF with a 22 mm front, its two upper front corners cut at 45°, two window braces, 50 L of net air; the woofer 232 mm under the coax |
| Overall | about 1.09 m tall on four printed feet on gel pads, leaning back 2° (the front feet are 9 mm taller); the tweeter 906 mm above the floor, aimed at seated ear height |
| Head | 360 mm wide, 6 L of air behind the coax, 6.6 kg with the coax; printed in PETG nose up without supports, 360 x 282 mm on the bed and 228 mm high, with one pause to set its four magnets in |

## How it works

- **Bass.** The woofer faces forward. The two passive radiators sit on the side panels, facing each other, so their
  push on the cabinet cancels. With 35 g added to each, the box tunes to 29.6 Hz: deep bass without a port's noise
  and without a port's length to fit.
- **Mid and treble.** The coax puts the mid cone and the tweeter on one axis, so they stay in step as you move off
  axis. Its sealed bubble holds 6 L and is damped with wool. Round the driver the head's front is a flat ring that
  rolls back to four rounded petals, chosen in a simulation study for the smoothest sound across angles; the head as
  built was simulated on the box again and passed against that study (`head/README.md`, "Head simulation"). Its lower
  part is cut flush with the box, and the head is placed so that the coax lines up in time with the woofer at the
  219 Hz crossover.
- **Crossover.** Fitted as VituixCAD's optimiser does, all parts at once, on SB's and SICA's measured files, with the
  coax's off-axis response from SICA's polar plots and the Q head's and the box's effect from their simulation
  (refitted 2026-12-25, with the woofer 232 mm under the coax). The mid hands over to the tweeter at 3.1 kHz, above the 3 kHz that
  SICA gives as the tweeter's minimum. A resistor, coil and capacitor across the woofer keep its low-pass filter from
  resonating with the cone's mass; without them the woofer would play about 2.5 dB too loud near 80 Hz. The coax is
  wired with reversed polarity on purpose (see the build guide).

![Predicted response](analysis/charts/13_response.png)

More charts are in `analysis/charts/`: bass and radiator options (11), cone travel (12), directivity (14),
impedance (15), the coax mid's cone travel and the speaker off axis (16), maximum level (17), the crossover's filters (18) and the stocked
parts against the fitted values (19). The reasoning behind every choice is in
[`docs/sound-design.md`](docs/sound-design.md).

| | | |
|---|---|---|
| ![The head from the side](head/renders/01_side_left.png) | ![Inside the box](box/renders/assembly_cutaway_left_side_off.png) | ![Crossover board C with its parts](box/renders/board_C_parts.png) |
| the head | the box with its left side off: braces, radiator, boards, feet | crossover board C with its parts on, as wired on sheet B11 |

## What you need (one speaker)

- **Drivers:** 1 x SB23CACS45-4, 2 x SB20PFCR-00, 1 x SICA 5.5 C 1.5 CP (Z002810). The aluminium-cone SB23NBACS45-4
  has the same bass, but the crossover was fitted to the ceramic one.
- **Crossover:** 14 parts, one per position: Jantzen coils, capacitors and 20 W resistors from quint-store, and a
  50 W resistor (Arcol HS50, which quint-store doesn't stock) on an aluminium plate. About EUR 172 a speaker at
  quint-store's prices of 2026-12-24. The list with shop references is `analysis/parts_bom.json`; section 2 of the
  build guide repeats it with the boards. Buy them after measuring (see Building it): the refit may change values.
- **Wood and hardware:** half a 2440 x 1220 sheet of 19 mm MDF (one sheet makes the pair), a 260 x 733 piece of
  22 mm MDF, glue, sealant, screws, T-nuts, inserts, M8 bolts and steel pins and gel pads for the printed feet, felt, binding posts. All are itemised in
  section 2 of [`docs/box-build.md`](docs/box-build.md).
- **Printing:** PETG. The head needs a bed of at least 360 x 282 mm and 228 mm of height (a Kobra 3 Max class
  printer), and a pause in its print to drop in four magnets; every other part fits a common bed. The head alone is
  about 4.0 kg of plastic.
- **Tools:** a table or track saw, a router with a circle jig, a drill with a depth stop, a soldering iron, and for
  the final check a measurement microphone with REW (or an impedance meter for the tuning).

## Building it

Measure first, then fit the crossover: the crossover parts are bought last.

1. **Read the open points** below. Order the drivers, the MDF, the hardware and the gel pads, but not the crossover parts.
2. **Squash-test one gel pad (a bean)** before printing the feet (build guide, section 12): press it under about 4 kg
   overnight and measure it before and after. If it loses 0.5 mm or more, change the feet's numbers first. The box's
   height is final: the tweeter stays at 906 mm.
3. **Print the test pieces first:** for the head, the seam, the seat, a foot, the gel pads' pockets and the magnets
   (`head/README.md`, "Before printing"); for the box, the grommet test and one back foot.
4. **Print the parts:** the head, its tail, ring and guard, the drilling and cable guides (`head/print/`), and the
   driver guards (`box/print/`). Not the crossover boards yet.
5. **Build the box** with [`docs/box-build.md`](docs/box-build.md): cut list, every hole, the glue-up compartment by
   compartment, sealing, lining, the drivers (10.2), the feet and their tilt (10.3, before anything goes on the top),
   then the guards and head (11, `head/README.md`). Leave out the boards (10.1). The dimensioned sheets are in
   `box/drawings/box_drawings.pdf`, and the hole and screw tables in `box/drawings/B00_tables.md`.
6. **Measure** each driver in the finished speaker ([`docs/measuring.md`](docs/measuring.md)) and send the files. The
   crossover is refitted to them, which fixes the final parts list and boards.
7. **Buy the crossover parts, print the boards, wire and mount them** through the woofer's cut-out (build guide, 10.1).
8. **Check the tuning** (build guide, section 13) and measure once more, against the refit's prediction.

The whole speaker can be looked at in 3D. In the browser on GitHub: [`box/assembly.stl`](box/assembly.stl), the outside in
one colour (GitHub's viewer shows only STL files, up to 10 MB). In colour, with the inside: `box/assembly.glb` (the head alone:
`head/closed_head.glb`), in Windows 3D Viewer or any glTF viewer.

## What is where

| Path | Contents |
|---|---|
| `head/` | the Q head: the Blender build script, the print files (`print/*.stl`), renders, checks and tests. Start with `head/README.md` |
| `box/` | the MDF box (layout, drawings, cut list), the two printed crossover boards, the whole-speaker 3D model (`assembly.glb`, and `assembly.stl` for GitHub's viewer), and the guards for the woofer and the passive radiators. The build guide is `docs/box-build.md` |
| `analysis/` | the sound design: bass alignment, crossover model, system response, loudness limits; the makers' measured driver files, and curves traced from the datasheets |
| `docs/` | the box's build guide, the sound-design note, and the design documents with their drawings (`docs/superpowers/specs/`) |
| `datasheets/` | the drivers' datasheets and the passive radiators' data |
| `passive_3_way_speaker_build_plan.md` | the original build plan |

## Rebuilding the files

Blender 5.3, run headless, builds the head, the guards, the crossover boards and the whole-speaker model. Python 3 with
NumPy, SciPy, Matplotlib, PyMuPDF and openpyxl runs the analysis. The box's sizes all come from one file,
`box/box_layout.py`, and the head's from `head/layout.py`; change a number there and rebuild.

```bash
B="/path/to/blender"                                   # Blender 5.3
cd head && "$B" -b --factory-startup --python build_closed_head.py && cd ..   # the head (more steps in head/README.md)
python analysis/sound_design.py                       # bass, crossover and system charts 11-18
python analysis/parts_round.py                        # the stocked parts (parts_bom.json) and chart 19
python box/box_layout.py && python box/box_drawings.py  # box report, drawings B01-B09, hole tables
python box/board_layout.py && python box/board_wiring.py  # crossover boards: layout, joints, wiring sheets B09-B12
cd box && "$B" -b --python build_board.py && "$B" -b --python render_boards.py && cd ..   # board print files, renders
cd box && "$B" -b ../head/closed_head.blend --python build_box.py             # the whole-speaker model
```

The tests run with pytest from each folder (`head/tests`, `analysis/tests`, `box/tests`). The ones that need Blender
skip where it is missing, and the box's two build tests also wait for the head's model (build the head first).

## Open points

- **The crossover is a prediction.** It rests on the makers' measured files, SICA's polar plots and the simulation of
  the Q head on the box (refitted to them on 2026-12-25, with the woofer 232 mm under the coax and 1.55 mm behind it).
  The head's own dip near 1 kHz stays: the listening window is within 2.2 dB (0.77 dB rms). One thing the model cannot
  know: the tweeter's timing against the mid (SICA's files carry no phase, SICA's own crossover holds no delay, and
  SICA's measurement cannot tell). The driver's construction suggests the tweeter is early, perhaps 60-90 µs
  (reasoned, not measured): 50-100 µs early opens a dip of 1.4-7.5 dB near 5 kHz; 40-65 µs late, which is less
  likely, 6-16 dB near 4 kHz. The refit is more sensitive to this than the fit before it.
  So measure the built speaker, refit in this project's model, and only then buy the parts
  ([`docs/measuring.md`](docs/measuring.md)).
- **The tweeter's power rating is unknown:** SICA publishes none. Music carries little power above 8 kHz, but long
  full-power test tones could harm it, and they would overload its 20 W series resistor (28 W from a 100 W sine near
  10 kHz).
- **The radiators' added mass:** SB gives no maximum for the SB20PFCR-00. Check the 35 g with SB or a dealer.
- **The compensation resistor gets hot on test tones:** up to 64 W from a 100 W sine at 50 Hz, about 1 W with music.
  That is why it sits on an aluminium plate.
- **The amplifier should be rated into 2 Ω**, since the load dips to 3.1 Ω in the deep bass (the owner's decision:
  keep the 4 Ω woofer).
- **The iron-core coils' saturation is reasoned, not measured:** the test the bounds come from was made on a coil
  with a smaller core than L1's and Lz's ([`docs/sound-design.md`](docs/sound-design.md), section 4).

## Not included

This public copy leaves out the working notes (`tasks/`, `docs/superpowers/plans/`), an owner's sketch, and the
charts and drawings that show a superseded design. Some files still mention them.

One test (`analysis/tests/test_bass_pr.py`) reads another project from the folder next to this one,
`loudspeaker-sim`, as a cross-check. It is not part of this repository; the test skips without it.

## Licences

- Code (the Python scripts and the slicer settings): MIT, see `LICENSE`.
- Everything else made for this project (the designs, print files, renders, drawings, data and documents):
  CC BY-SA 4.0, see `LICENSE-DESIGN.txt`.
- The PDFs in `datasheets/` are the manufacturers' documents (SB Acoustics, SICA), included for reference. Neither
  licence covers them.
- The manufacturers' measurement files are theirs too, included for reference and not covered by either licence:
  `analysis/sb23cacs45_4/*.frd` and `*.zma` (SB Acoustics) and `analysis/sica_z002810/rz002810frdandzma.zip` (SICA).
  Each folder's `SOURCES.md` says where they come from. The files written from SICA's zip
  (`analysis/sica_z002810/Z002810_*.frd`, `.zma`) are SICA's measurements in another format, with a phase calculated
  here.
- Several scripts are forked from the owner's earlier project, `printed-transmission-line-speaker` (MIT); each says
  so at its top.
